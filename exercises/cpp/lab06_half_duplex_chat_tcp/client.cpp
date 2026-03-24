/*
 * Lab 06 – Half Duplex Chat Client (C++)
 *
 * Half duplex: only ONE side transmits at a time.
 * Turn order: Server sends first → Client replies → repeat.
 * Type "quit" to end.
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
const int   PORT = 5003;
const int   BUFSIZE = 1024;

int main() {
    int sock_fd = socket(AF_INET, SOCK_STREAM, 0);

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    connect(sock_fd, (struct sockaddr*)&addr, sizeof(addr));
    std::cout << "[Half Duplex Client] Connected to " << HOST << ":" << PORT << "\n";
    std::cout << "[Client] Server sends first. Wait for server message.\n\n";

    char buf[BUFSIZE];
    while (true) {
        // --- Client RECEIVES ---
        memset(buf, 0, BUFSIZE);
        int bytes = recv(sock_fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) { std::cout << "[Client] Server disconnected.\n"; break; }
        std::string msg(buf);
        std::cout << "[Client] Server: " << msg << "\n";
        if (msg == "quit") { std::cout << "[Client] Server ended the chat.\n"; break; }

        // --- Client SENDS ---
        std::string reply;
        std::cout << "[Client] You: ";
        std::getline(std::cin, reply);
        send(sock_fd, reply.c_str(), reply.size(), 0);
        if (reply == "quit") { std::cout << "[Client] Ending chat.\n"; break; }
    }

    close(sock_fd);
    return 0;
}
