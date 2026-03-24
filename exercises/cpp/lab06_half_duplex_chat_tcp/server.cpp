/*
 * Lab 06 – Half Duplex Chat Server (C++)
 *
 * Half duplex: only ONE side transmits at a time.
 * Turn order: Server sends first → Client replies → repeat.
 * Type "quit" to end.
 *
 * Compile: g++ -o server server.cpp
 * Run:     ./server
 */

#include <iostream>
#include <string>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST = "127.0.0.1";
const int   PORT = 5003;
const int   BUFSIZE = 1024;

int main() {
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    bind(server_fd, (struct sockaddr*)&addr, sizeof(addr));
    listen(server_fd, 1);
    std::cout << "[Half Duplex Server] Listening on " << HOST << ":" << PORT << " ...\n";

    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);
    int conn_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
    std::cout << "[Server] Client connected: " << inet_ntoa(client_addr.sin_addr) << "\n";
    std::cout << "[Server] You send first. Type 'quit' to end.\n\n";

    char buf[BUFSIZE];
    while (true) {
        // --- Server SENDS ---
        std::string msg;
        std::cout << "[Server] You: ";
        std::getline(std::cin, msg);
        send(conn_fd, msg.c_str(), msg.size(), 0);
        if (msg == "quit") { std::cout << "[Server] Ending chat.\n"; break; }

        // --- Server RECEIVES ---
        memset(buf, 0, BUFSIZE);
        int bytes = recv(conn_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) { std::cout << "[Server] Client disconnected.\n"; break; }
        std::string reply(buf);
        std::cout << "[Server] Client: " << reply << "\n";
        if (reply == "quit") { std::cout << "[Server] Client ended the chat.\n"; break; }
    }

    close(conn_fd);
    close(server_fd);
    return 0;
}
