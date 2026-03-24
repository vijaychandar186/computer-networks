/*
 * Lab 03 – Simple TCP/IP Server (C++)
 *
 * - Binds to localhost:5000
 * - Accepts one client connection
 * - Receives messages, prints them, sends a response
 * - Exits when client sends "quit"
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
const int   PORT = 5000;
const int   BUFSIZE = 1024;

int main() {
    // 1. Create TCP socket
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) {
        perror("socket");
        return 1;
    }

    // Allow immediate reuse of the port after restart
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    // 2. Bind
    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    if (bind(server_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind");
        return 1;
    }

    // 3. Listen
    listen(server_fd, 1);
    std::cout << "[Server] Listening on " << HOST << ":" << PORT << " ...\n";

    // 4. Accept
    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);
    int conn_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
    if (conn_fd < 0) {
        perror("accept");
        return 1;
    }
    std::cout << "[Server] Client connected: " << inet_ntoa(client_addr.sin_addr)
              << ":" << ntohs(client_addr.sin_port) << "\n";

    char buf[BUFSIZE];

    while (true) {
        // 5. Receive
        memset(buf, 0, BUFSIZE);
        int bytes = recv(conn_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) {
            std::cout << "[Server] Client disconnected.\n";
            break;
        }

        std::string message(buf);
        std::cout << "[Server] Received: " << message << "\n";

        if (message == "quit") {
            std::string bye = "Goodbye!";
            send(conn_fd, bye.c_str(), bye.size(), 0);
            break;
        }

        // 6. Send response
        std::string response;
        std::cout << "[Server] Enter response: ";
        std::getline(std::cin, response);
        send(conn_fd, response.c_str(), response.size(), 0);
    }

    close(conn_fd);
    close(server_fd);
    std::cout << "[Server] Closed.\n";
    return 0;
}
