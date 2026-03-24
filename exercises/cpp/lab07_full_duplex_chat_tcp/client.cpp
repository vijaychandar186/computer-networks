/*
 * Lab 07 – Full Duplex Chat Client (C++)
 *
 * Full duplex: both sides send/receive simultaneously using two threads.
 * Type "quit" to end.
 *
 * Compile: g++ -o client client.cpp -lpthread
 * Run:     ./client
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
            std::cout << "\n[Client] Server disconnected.\n";
            stop_flag = true;
            break;
        }
        std::string msg(buf);
        std::cout << "\n[Server]: " << msg << "\n[Client] You: " << std::flush;
        if (msg == "quit") {
            std::cout << "\n[Client] Server ended chat.\n";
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
        std::cout << "[Client] You: ";
        std::getline(std::cin, msg);
        if (stop_flag) break;
        send(fd, msg.c_str(), msg.size(), 0);
        if (msg == "quit") {
            std::cout << "[Client] Ending chat.\n";
            stop_flag = true;
            break;
        }
    }
    return nullptr;
}

int main() {
    int sock_fd = socket(AF_INET, SOCK_STREAM, 0);

    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    connect(sock_fd, (struct sockaddr*)&addr, sizeof(addr));
    std::cout << "[Full Duplex Client] Connected to " << HOST << ":" << PORT << "\n";
    std::cout << "[Client] Chat started. Type 'quit' to end.\n\n";

    ThreadArgs args{sock_fd};
    pthread_t t_recv, t_send;
    pthread_create(&t_recv, nullptr, recv_thread, &args);
    pthread_create(&t_send, nullptr, send_thread, &args);

    pthread_join(t_recv, nullptr);
    pthread_join(t_send, nullptr);

    close(sock_fd);
    std::cout << "[Client] Closed.\n";
    return 0;
}
