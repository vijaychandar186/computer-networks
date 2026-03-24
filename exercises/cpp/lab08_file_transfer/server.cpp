/*
 * Lab 08 – File Transfer Protocol Server (C++)
 *
 * Commands (sent by client):
 *   LIST              – list files in server_files/
 *   DOWNLOAD <file>   – send file to client
 *   UPLOAD <file>     – receive file from client
 *   QUIT              – close connection
 *
 * Files chunked in 4096-byte blocks to handle large files.
 *
 * Compile: g++ -o server server.cpp
 * Run:     ./server
 */

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <cstring>
#include <cstdio>
#include <dirent.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST       = "127.0.0.1";
const int   PORT       = 5005;
const int   BUFSIZE    = 4096;
const char* SERVER_DIR = "server_files/";

// Send exactly `n` bytes
bool send_all(int fd, const char* buf, size_t n) {
    size_t sent = 0;
    while (sent < n) {
        int r = send(fd, buf + sent, n - sent, 0);
        if (r <= 0) return false;
        sent += r;
    }
    return true;
}

// Receive exactly `n` bytes
bool recv_all(int fd, char* buf, size_t n) {
    size_t got = 0;
    while (got < n) {
        int r = recv(fd, buf + got, n - got, 0);
        if (r <= 0) return false;
        got += r;
    }
    return true;
}

void send_file(int conn_fd, const std::string& path) {
    struct stat st;
    if (stat(path.c_str(), &st) != 0) {
        std::string err = "ERROR File not found";
        send(conn_fd, err.c_str(), err.size(), 0);
        return;
    }
    long filesize = st.st_size;

    // Header: "OK <size>\n"
    std::string header = "OK " + std::to_string(filesize) + "\n";
    send(conn_fd, header.c_str(), header.size(), 0);

    // Wait for READY
    char ack[16]{};
    recv(conn_fd, ack, 5, 0);
    if (std::string(ack, 5) != "READY") return;

    // Send file data
    std::ifstream f(path, std::ios::binary);
    char buf[BUFSIZE];
    long sent = 0;
    while (sent < filesize) {
        f.read(buf, BUFSIZE);
        int chunk = f.gcount();
        if (!send_all(conn_fd, buf, chunk)) break;
        sent += chunk;
    }
    std::cout << "[Server] Sent '" << path << "' (" << sent << " bytes)\n";
}

void recv_file(int conn_fd, const std::string& filename) {
    // Send READY to client to start transfer
    send(conn_fd, "READY", 5, 0);

    // Receive header: "SIZE <n>\n"
    char hdr[64]{};
    int h = recv(conn_fd, hdr, sizeof(hdr) - 1, 0);
    if (h <= 0) return;
    long filesize = 0;
    sscanf(hdr, "SIZE %ld", &filesize);

    // Acknowledge
    send(conn_fd, "READY", 5, 0);

    std::string path = std::string(SERVER_DIR) + filename;
    std::ofstream f(path, std::ios::binary);
    char buf[BUFSIZE];
    long received = 0;
    while (received < filesize) {
        int chunk = recv(conn_fd, buf, std::min((long)BUFSIZE, filesize - received), 0);
        if (chunk <= 0) break;
        f.write(buf, chunk);
        received += chunk;
    }
    std::cout << "[Server] Received '" << filename << "' (" << received << " bytes)\n";
    send(conn_fd, "DONE", 4, 0);
}

int main() {
    mkdir(SERVER_DIR, 0755);

    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    bind(server_fd, (struct sockaddr*)&addr, sizeof(addr));
    listen(server_fd, 1);
    std::cout << "[FTP Server] Listening on " << HOST << ":" << PORT << "\n";
    std::cout << "[FTP Server] Serving: " << SERVER_DIR << "\n";

    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);
    int conn_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
    std::cout << "[Server] Client connected.\n";

    char buf[BUFSIZE];
    while (true) {
        memset(buf, 0, BUFSIZE);
        int bytes = recv(conn_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) break;

        std::string command(buf);
        // Trim newline
        while (!command.empty() && (command.back()=='\n'||command.back()=='\r'))
            command.pop_back();
        std::cout << "[Server] Command: " << command << "\n";

        std::string cmd = command.substr(0, command.find(' '));
        std::string arg = (command.find(' ') != std::string::npos)
                          ? command.substr(command.find(' ') + 1) : "";

        if (cmd == "QUIT") {
            send(conn_fd, "BYE", 3, 0);
            break;
        } else if (cmd == "LIST") {
            DIR* dir = opendir(SERVER_DIR);
            std::string listing;
            if (dir) {
                struct dirent* entry;
                while ((entry = readdir(dir))) {
                    if (entry->d_name[0] != '.')
                        listing += std::string(entry->d_name) + "\n";
                }
                closedir(dir);
            }
            if (listing.empty()) listing = "(empty)";
            send(conn_fd, listing.c_str(), listing.size(), 0);
        } else if (cmd == "DOWNLOAD") {
            send_file(conn_fd, std::string(SERVER_DIR) + arg);
        } else if (cmd == "UPLOAD") {
            recv_file(conn_fd, arg);
        } else {
            send(conn_fd, "ERROR Unknown command", 21, 0);
        }
    }

    close(conn_fd);
    close(server_fd);
    std::cout << "[Server] Closed.\n";
    return 0;
}
