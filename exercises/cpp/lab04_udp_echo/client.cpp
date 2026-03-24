/*
 * Lab 04 – UDP Echo Client (C++)
 *
 * - Sends a message to the echo server
 * - Waits for the echo reply and prints it
 * - Type "quit" to exit
 *
 * Compile: g++ -o client client.cpp
 * Run:     ./client
 */

#include <iostream>
#include <string>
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

    struct sockaddr_in server_addr{};
    server_addr.sin_family      = AF_INET;
    server_addr.sin_port        = htons(PORT);
    server_addr.sin_addr.s_addr = inet_addr(HOST);

    std::cout << "[UDP Echo Client] Sending to " << HOST << ":" << PORT << "\n";

    char buf[BUFSIZE];
    socklen_t addr_len = sizeof(server_addr);

    while (true) {
        std::string message;
        std::cout << "[Client] Enter message: ";
        std::getline(std::cin, message);

        sendto(sock_fd, message.c_str(), message.size(), 0,
               (struct sockaddr*)&server_addr, sizeof(server_addr));

        memset(buf, 0, BUFSIZE);
        recvfrom(sock_fd, buf, BUFSIZE - 1, 0,
                 (struct sockaddr*)&server_addr, &addr_len);
        std::cout << "[Client] Echo received: " << buf << "\n";

        if (message == "quit") break;
    }

    close(sock_fd);
    std::cout << "[Client] Done.\n";
    return 0;
}
