/*
 * Lab 07 – Full Duplex Chat Server (C++)
 *
 * Full duplex: both sides send/receive simultaneously using two threads.
 * Type "quit" to end.
 *
 * Compile: g++ -o server server.cpp -lpthread
 * Run:     ./server
 */

#include <iostream>
#include <string>
#include <cstring>
#include <atomic>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <pthread.h>

const char* HOST = "127.0.0.1";
const int   PORT = 5004;
const int   BUFSIZE = 1024;

std::atomic<bool> stop_flag{false};

struct ThreadArgs { int fd; };

void* recv_thread(void* arg) {
    int fd = ((ThreadArgs*)arg)->fd;
    char buf[BUFSIZE];
    while (!stop_flag) {
        memset(buf, 0, BUFSIZE);
        int bytes = recv(fd, buf, BUFSIZE - 1, 0);
        if (bytes <= 0) {
            std::cout << "\n[Server] Client disconnected.\n";
            stop_flag = true;
            break;
        }
        std::string msg(buf);
        std::cout << "\n[Client]: " << msg << "\n[Server] You: " << std::flush;
        if (msg == "quit") {
            std::cout << "\n[Server] Client ended chat.\n";
            stop_flag = true;
            break;
        }
    }
    return nullptr;
}

void* send_thread(void* arg) {
    int fd = ((ThreadArgs*)arg)->fd;
    while (!stop_flag) {
        std::string msg;
        std::cout << "[Server] You: ";
        std::getline(std::cin, msg);
        if (stop_flag) break;
        send(fd, msg.c_str(), msg.size(), 0);
        if (msg == "quit") {
            std::cout << "[Server] Ending chat.\n";
            stop_flag = true;
            break;
        }
    }
    return nullptr;
}

int main() {
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    struct sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port   = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    bind(server_fd, (struct sockaddr*)&addr, sizeof(addr));
    listen(server_fd, 1);
    std::cout << "[Full Duplex Server] Listening on " << HOST << ":" << PORT << " ...\n";

    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);
    int conn_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
    std::cout << "[Server] Client connected: " << inet_ntoa(client_addr.sin_addr) << "\n";
    std::cout << "[Server] Chat started. Type 'quit' to end.\n\n";

    ThreadArgs args{conn_fd};
    pthread_t t_recv, t_send;
    pthread_create(&t_recv, nullptr, recv_thread, &args);
    pthread_create(&t_send, nullptr, send_thread, &args);

    pthread_join(t_recv, nullptr);
    pthread_join(t_send, nullptr);

    close(conn_fd);
    close(server_fd);
    std::cout << "[Server] Closed.\n";
    return 0;
}
