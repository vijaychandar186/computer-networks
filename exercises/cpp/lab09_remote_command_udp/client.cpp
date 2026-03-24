/*
 * Lab 09 – Remote Command Execution Client (C++, UDP)
 *
 * - Sends shell commands to the server over UDP
 * - Prints the server's output
 * - Type "quit" to shut the server down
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

const char* HOST    = "127.0.0.1";
const int   PORT    = 5006;
const int   BUFSIZE = 65535;

int main() {
    int sock_fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock_fd < 0) { perror("socket"); return 1; }

    // Set receive timeout: 15 seconds
    struct timeval tv{15, 0};
    setsockopt(sock_fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    struct sockaddr_in server_addr{};
    server_addr.sin_family      = AF_INET;
    server_addr.sin_port        = htons(PORT);
    server_addr.sin_addr.s_addr = inet_addr(HOST);

    std::cout << "[Remote Cmd Client] Sending to " << HOST << ":" << PORT << "\n";
    std::cout << "[Client] Type a command. 'quit' to exit.\n\n";

    char* recv_buf = new char[BUFSIZE];
    socklen_t addr_len = sizeof(server_addr);

    while (true) {
        std::string command;
        std::cout << "[Client] Command: ";
        std::getline(std::cin, command);
        if (command.empty()) continue;

        sendto(sock_fd, command.c_str(), command.size(), 0,
               (struct sockaddr*)&server_addr, sizeof(server_addr));

        memset(recv_buf, 0, BUFSIZE);
        int bytes = recvfrom(sock_fd, recv_buf, BUFSIZE - 1, 0,
                             (struct sockaddr*)&server_addr, &addr_len);
        if (bytes < 0) {
            std::cout << "[Client] No response (timeout).\n";
        } else {
            std::cout << "[Server Output]:\n" << recv_buf << "\n";
            std::cout << std::string(40, '-') << "\n";
        }

        if (command == "quit") break;
    }

    delete[] recv_buf;
    close(sock_fd);
    std::cout << "[Client] Done.\n";
    return 0;
}
