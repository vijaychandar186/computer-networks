/*
 * Lab 03 – Simple TCP/IP Client (C++)
 *
 * - Connects to server at localhost:5000
 * - Sends user-typed messages
 * - Prints server responses
 * - Type "quit" to end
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
const int   PORT = 5000;
const int   BUFSIZE = 1024;

int main() {
    int sock_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (sock_fd < 0) { perror("socket"); return 1; }

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    if (connect(sock_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("connect");
        return 1;
    }
    std::cout << "[Client] Connected to " << HOST << ":" << PORT << "\n";

    char buf[BUFSIZE];
    while (true) {
        std::string message;
        std::cout << "[Client] Enter message: ";
        std::getline(std::cin, message);

        send(sock_fd, message.c_str(), message.size(), 0);

        memset(buf, 0, BUFSIZE);
        int bytes = recv(sock_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) {
            std::cout << "[Client] Server disconnected.\n";
            break;
        }
        std::cout << "[Client] Server replied: " << buf << "\n";

        if (message == "quit") break;
    }

    close(sock_fd);
    std::cout << "[Client] Connection closed.\n";
    return 0;
}
