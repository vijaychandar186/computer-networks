/*
 * Lab 09 – Remote Command Execution Server (C++, UDP)
 *
 * - Receives shell commands from client over UDP
 * - Executes command using popen()
 * - Sends output back to client
 * - "quit" shuts the server down
 *
 * Compile: g++ -o server server.cpp
 * Run:     ./server
 *
 * NOTE: Educational/lab use only on trusted/local networks.
 */

#include <iostream>
#include <string>
#include <cstring>
#include <cstdio>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST    = "127.0.0.1";
const int   PORT    = 5006;
const int   BUFSIZE = 65535;

std::string run_command(const std::string& cmd) {
    FILE* pipe = popen(cmd.c_str(), "r");
    if (!pipe) return "ERROR: popen failed";
    std::string output;
    char buf[256];
    while (fgets(buf, sizeof(buf), pipe))
        output += buf;
    pclose(pipe);
    return output.empty() ? "(no output)" : output;
}

int main() {
    int sock_fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock_fd < 0) { perror("socket"); return 1; }

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    if (bind(sock_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind"); return 1;
    }
    std::cout << "[Remote Cmd Server] Listening on " << HOST << ":" << PORT << "\n";

    char buf[1024];
    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);

    while (true) {
        memset(buf, 0, sizeof(buf));
        int bytes = recvfrom(sock_fd, buf, sizeof(buf) - 1, 0,
                             (struct sockaddr*)&client_addr, &client_len);
        if (bytes < 0) { perror("recvfrom"); break; }

        std::string command(buf);
        std::cout << "[Server] Command from " << inet_ntoa(client_addr.sin_addr)
                  << ": " << command << "\n";

        if (command == "quit") {
            std::string msg = "Server shutting down.";
            sendto(sock_fd, msg.c_str(), msg.size(), 0,
                   (struct sockaddr*)&client_addr, client_len);
            std::cout << "[Server] Quit received. Shutting down.\n";
            break;
        }

        std::string output = run_command(command);
        // Truncate to fit UDP
        if (output.size() > (size_t)(BUFSIZE - 100))
            output = output.substr(0, BUFSIZE - 100) + "\n...(truncated)";

        sendto(sock_fd, output.c_str(), output.size(), 0,
               (struct sockaddr*)&client_addr, client_len);
    }

    close(sock_fd);
    return 0;
}
