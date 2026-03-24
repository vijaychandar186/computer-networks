/*
 * Lab 05 – Concurrent TCP Day-Time Server (C++)
 *
 * - Accepts multiple clients simultaneously using POSIX threads
 * - Each client sends: "date", "time", "datetime", or "quit"
 * - Server responds with current date/time
 *
 * Compile: g++ -o server server.cpp -lpthread
 * Run:     ./server
 */

#include <iostream>
#include <string>
#include <cstring>
#include <ctime>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <pthread.h>

const char* HOST = "127.0.0.1";
const int   PORT = 5002;
const int   BUFSIZE = 256;

std::string get_date() {
    time_t now = time(nullptr);
    char buf[64];
    strftime(buf, sizeof(buf), "%Y-%m-%d", localtime(&now));
    return std::string(buf);
}

std::string get_time() {
    time_t now = time(nullptr);
    char buf[64];
    strftime(buf, sizeof(buf), "%H:%M:%S", localtime(&now));
    return std::string(buf);
}

std::string get_datetime() {
    time_t now = time(nullptr);
    char buf[64];
    strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", localtime(&now));
    return std::string(buf);
}

// Thread entry — handles one client
void* handle_client(void* arg) {
    int conn_fd = *(int*)arg;
    delete (int*)arg;

    struct sockaddr_in peer{};
    socklen_t peer_len = sizeof(peer);
    getpeername(conn_fd, (struct sockaddr*)&peer, &peer_len);
    std::cout << "[Server] Thread started for "
              << inet_ntoa(peer.sin_addr) << ":" << ntohs(peer.sin_port) << "\n";

    char buf[BUFSIZE];
    while (true) {
        memset(buf, 0, BUFSIZE);
        int bytes = recv(conn_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) {
            std::cout << "[Server] Client " << inet_ntoa(peer.sin_addr) << " disconnected.\n";
            break;
        }

        std::string req(buf);
        // Trim trailing newline/spaces
        while (!req.empty() && (req.back() == '\n' || req.back() == '\r' || req.back() == ' '))
            req.pop_back();

        std::string response;
        if (req == "date")         response = get_date();
        else if (req == "time")    response = get_time();
        else if (req == "datetime") response = get_datetime();
        else if (req == "quit")    { send(conn_fd, "Goodbye!", 8, 0); break; }
        else                       response = "Invalid request. Use: date | time | datetime | quit";

        send(conn_fd, response.c_str(), response.size(), 0);
    }

    close(conn_fd);
    return nullptr;
}

int main() {
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) { perror("socket"); return 1; }

    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    if (bind(server_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind"); return 1;
    }
    listen(server_fd, 5);
    std::cout << "[Concurrent Day-Time Server] Listening on " << HOST << ":" << PORT << " ...\n";
    std::cout << "[Server] Accepts: date | time | datetime | quit\n";

    while (true) {
        struct sockaddr_in client_addr{};
        socklen_t client_len = sizeof(client_addr);
        int* conn_fd = new int;
        *conn_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
        if (*conn_fd < 0) { delete conn_fd; continue; }

        pthread_t tid;
        pthread_create(&tid, nullptr, handle_client, conn_fd);
        pthread_detach(tid);   // auto-cleanup when thread exits
    }

    close(server_fd);
    return 0;
}
