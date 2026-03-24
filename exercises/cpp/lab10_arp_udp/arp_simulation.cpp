/*
 * Lab 10 – ARP Simulation Using UDP (C++)
 *
 * Models ARP (Address Resolution Protocol) using UDP sockets.
 * A central ARP server holds an IP→MAC table.
 * Client nodes send ARP requests; server replies with MAC or NOT_FOUND.
 *
 * Compile: g++ -o arp_simulation arp_simulation.cpp
 * Run server: ./arp_simulation server
 * Run client: ./arp_simulation client
 */

#include <iostream>
#include <string>
#include <map>
#include <sstream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST    = "127.0.0.1";
const int   PORT    = 5007;
const int   BUFSIZE = 2048;
const char  SEP     = '|';

// ---- Tokenizer ----
std::vector<std::string> split(const std::string& s, char delim) {
    std::vector<std::string> tokens;
    std::istringstream ss(s);
    std::string tok;
    while (std::getline(ss, tok, delim)) tokens.push_back(tok);
    return tokens;
}

// ===========================================================
// ARP Server
// ===========================================================
void run_server() {
    std::map<std::string, std::string> arp_table = {
        {"192.168.1.1", "AA:BB:CC:DD:EE:01"},
        {"192.168.1.2", "AA:BB:CC:DD:EE:02"},
        {"192.168.1.3", "AA:BB:CC:DD:EE:03"},
        {"10.0.0.1",    "11:22:33:44:55:01"},
        {"10.0.0.2",    "11:22:33:44:55:02"},
    };

    int sock_fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);
    bind(sock_fd, (struct sockaddr*)&addr, sizeof(addr));

    std::cout << "[ARP Server] Running on " << HOST << ":" << PORT << "\n";
    std::cout << "[ARP Server] " << arp_table.size() << " pre-loaded entries.\n\n";

    char buf[BUFSIZE];
    struct sockaddr_in client_addr{};
    socklen_t client_len = sizeof(client_addr);

    while (true) {
        memset(buf, 0, BUFSIZE);
        recvfrom(sock_fd, buf, BUFSIZE - 1, 0, (struct sockaddr*)&client_addr, &client_len);
        std::string msg(buf);
        auto parts = split(msg, SEP);
        if (parts.empty()) continue;

        std::string cmd = parts[0];
        std::string response;

        if (cmd == "ARP_REQUEST") {
            std::string ip = (parts.size() > 1) ? parts[1] : "";
            auto it = arp_table.find(ip);
            if (it != arp_table.end())
                response = "ARP_REPLY|" + ip + "|" + it->second;
            else
                response = "ARP_NOT_FOUND|" + ip;
            std::cout << "[Server] Query " << ip << " -> "
                      << (it != arp_table.end() ? it->second : "NOT FOUND") << "\n";
        } else if (cmd == "ARP_ADD") {
            if (parts.size() >= 3) {
                arp_table[parts[1]] = parts[2];
                response = "ARP_ADDED|" + parts[1] + "|" + parts[2];
                std::cout << "[Server] Added " << parts[1] << " -> " << parts[2] << "\n";
            } else {
                response = "ERROR Malformed ARP_ADD";
            }
        } else if (cmd == "ARP_LIST") {
            response = "ARP_TABLE\n";
            for (auto& [ip, mac] : arp_table)
                response += ip + "   " + mac + "\n";
        } else if (cmd == "ARP_QUIT") {
            response = "ARP_SERVER_CLOSING";
            sendto(sock_fd, response.c_str(), response.size(), 0,
                   (struct sockaddr*)&client_addr, client_len);
            std::cout << "[Server] Quit. Shutting down.\n";
            break;
        } else {
            response = "ERROR Unknown command";
        }

        sendto(sock_fd, response.c_str(), response.size(), 0,
               (struct sockaddr*)&client_addr, client_len);
    }
    close(sock_fd);
}

// ===========================================================
// ARP Client
// ===========================================================
void run_client() {
    int sock_fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct timeval tv{5, 0};
    setsockopt(sock_fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    struct sockaddr_in server_addr{};
    server_addr.sin_family      = AF_INET;
    server_addr.sin_port        = htons(PORT);
    server_addr.sin_addr.s_addr = inet_addr(HOST);

    std::cout << "[ARP Client] Connected to ARP server at " << HOST << ":" << PORT << "\n";
    std::cout << "Commands:\n  query <ip>        – resolve IP to MAC\n"
                 "  add <ip> <mac>    – add entry\n  list – show table\n  quit\n\n";

    socklen_t addr_len = sizeof(server_addr);
    char recv_buf[BUFSIZE];

    while (true) {
        std::string input;
        std::cout << "[ARP] > ";
        std::getline(std::cin, input);
        if (input.empty()) continue;

        std::istringstream ss(input);
        std::string cmd; ss >> cmd;
        std::string message;

        if (cmd == "query") {
            std::string ip; ss >> ip;
            if (ip.empty()) { std::cout << "Usage: query <ip>\n"; continue; }
            message = "ARP_REQUEST|" + ip;
        } else if (cmd == "add") {
            std::string ip, mac; ss >> ip >> mac;
            if (ip.empty() || mac.empty()) { std::cout << "Usage: add <ip> <mac>\n"; continue; }
            message = "ARP_ADD|" + ip + "|" + mac;
        } else if (cmd == "list") {
            message = "ARP_LIST";
        } else if (cmd == "quit") {
            message = "ARP_QUIT";
        } else {
            std::cout << "Unknown command.\n"; continue;
        }

        sendto(sock_fd, message.c_str(), message.size(), 0,
               (struct sockaddr*)&server_addr, sizeof(server_addr));

        memset(recv_buf, 0, BUFSIZE);
        int bytes = recvfrom(sock_fd, recv_buf, BUFSIZE - 1, 0,
                             (struct sockaddr*)&server_addr, &addr_len);
        if (bytes < 0) { std::cout << "  Timeout.\n"; }
        else {
            std::string resp(recv_buf);
            auto parts = split(resp, '|');
            if (!parts.empty()) {
                if (parts[0] == "ARP_REPLY")
                    std::cout << "  " << parts[1] << "  ->  " << parts[2] << "  (resolved)\n";
                else if (parts[0] == "ARP_NOT_FOUND")
                    std::cout << "  " << parts[1] << "  ->  ??? (not in ARP table)\n";
                else
                    std::cout << "  " << resp << "\n";
            }
        }

        if (cmd == "quit") break;
    }
    close(sock_fd);
}

// ===========================================================
// Entry point
// ===========================================================
int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Usage: " << argv[0] << " <server|client>\n";
        return 1;
    }
    std::string mode(argv[1]);
    if (mode == "server")       run_server();
    else if (mode == "client")  run_client();
    else { std::cerr << "Unknown mode: " << mode << "\n"; return 1; }
    return 0;
}
