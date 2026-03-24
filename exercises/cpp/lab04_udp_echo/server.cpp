/*
 * Lab 04 – UDP Echo Server (C++)
 *
 * - Receives a datagram from any client
 * - Echoes the exact bytes back to the sender
 * - Stops when it receives "quit"
 *
 * Compile: g++ -o server server.cpp
 * Run:     ./server
 */

#include <iostream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST = "127.0.0.1";
const int   PORT = 5001;
const int   BUFSIZE = 1024;

int main() {
    int sock_fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock_fd < 0) { perror("socket"); return 1; }

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    if (bind(sock_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind");
        return 1;
    }
    std::cout << "[UDP Echo Server] Listening on " << HOST << ":" << PORT << " ...\n";

    char buf[BUFSIZE];
    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);

    while (true) {
        memset(buf, 0, BUFSIZE);
        int bytes = recvfrom(sock_fd, buf, BUFSIZE - 1, 0,
                             (struct sockaddr*)&client_addr, &client_len);
        if (bytes < 0) { perror("recvfrom"); break; }

        std::cout << "[Server] Received from "
                  << inet_ntoa(client_addr.sin_addr) << ":"
                  << ntohs(client_addr.sin_port) << " : " << buf << "\n";

        // Echo back
        sendto(sock_fd, buf, bytes, 0,
               (struct sockaddr*)&client_addr, client_len);
        std::cout << "[Server] Echoed back: " << buf << "\n";

        if (std::string(buf) == "quit") {
            std::cout << "[Server] Quit received. Shutting down.\n";
            break;
        }
    }

    close(sock_fd);
    return 0;
}
