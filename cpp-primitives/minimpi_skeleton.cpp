// minimpi_skeleton.cpp — boilerplate for implementing MPI primitives yourself.
//
// Build:  g++ -O2 -std=c++17 -pthread minimpi_skeleton.cpp -o minimpi
// Run:    ./minimpi <nranks> <test>
//         test = p2p | sendrecv | barrier | broadcast | allreduce | all
//
// Already done for you: TCP connections between every pair of ranks, the
// write_all/read_all helpers, the process launcher, and tests for each primitive.
// Your job: every function marked TODO in class Comm.

#include <arpa/inet.h>
#include <netdb.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>
#include <functional>
#include <iostream>

static void die(const char* msg) { perror(msg); std::exit(1); }

#define TODO(name)                                                       \
    do {                                                                 \
        fprintf(stderr, "[rank %d] TODO: implement %s\n", rank_, name);  \
        std::exit(2);                                                    \
    } while (0)

// ===================== Provided: byte-level helpers =========================
// Blocking: these loop until all n bytes have been written / read.
static void write_all(int fd, const void* buf, size_t n) {
    auto* p = static_cast<const char*>(buf);
    while (n > 0) {
        ssize_t k = ::write(fd, p, n);
        if (k <= 0) die("write");
        p += k; n -= k;
    }
}
static void read_all(int fd, void* buf, size_t n) {
    auto* p = static_cast<char*>(buf);
    while (n > 0) {
        ssize_t k = ::read(fd, p, n);
        if (k <= 0) die("read");
        p += k; n -= k;
    }
}

class Comm {
public:
    int rank() const { return rank_; }
    int size() const { return world_; }

    // ======================= YOUR CODE STARTS HERE ==========================
    // peers_[k] is a connected TCP socket to rank k (it is -1 for yourself).

    // Blocking send of `bytes` bytes to rank `dst`.
    void send(const void* buf, size_t bytes, int dst) {
        write_all(peers_[dst], buf, bytes);
    }

    // Blocking receive of exactly `bytes` bytes from rank `src`.
    void recv(void* buf, size_t bytes, int src) {
        read_all(peers_[src], buf, bytes);
    }

    // Send to dst and receive from src at the same time.
    // Think about: what happens if every rank calls send() with a 100 MB buffer
    // before calling recv()?
    void sendrecv(const void* sbuf, size_t sbytes, int dst,
                  void* rbuf, size_t rbytes, int src) {

        // either send or recv can be in their own thread
        // note: Thread NOT process
        // std::thread sendThread(&Comm::send, this, sbuf, sbytes, dst);
        std::thread recvThread(&Comm::recv, this, rbuf, rbytes, src);
        send(sbuf, sbytes, dst);
        // recv(rbuf, rbytes, src);

        // sendThread.join();
        recvThread.join();
    }

    // No rank returns until every rank has entered.
    // Start simple (everyone checks in with rank 0), then try for O(log p) rounds.
    void barrier() {
        char sbuf = 'a';
        char rbuf;

        /* sequential implementation */
        /*
        // Send a byte signaling that this proc is done
        for(int i = 0; i < size(); i++) {
            if (i != rank()) {
                send(&sbuf, 1, i);
            }
        }

        // Check the status of all other ranks
        for(int i = 0; i < size(); i++) {
            if (i != rank()) {
                recv(&rbuf, 1, i);
            }
        }
        */

        /* log_2(p) implementation */
        // - receive from left, send to right
        // - grow the distance between adjacent threads that are being sent
        //   to and received from by 2 each time to get the log_2(p) complexity
        for (int i = 1; i < size(); i = i * 2) {
            send(&sbuf, 1, (rank() + i) % size());
            recv(&rbuf, 1, (rank() - i + size()) % size());
        }
    }


    // Copy root's buf into buf on every rank.
    // Start simple (root sends to each rank), then try a tree.
    void broadcast(void* buf, size_t bytes, int root) {
        char sbuf = 'a';
        char rbuf;

        // if current rank is the root, broadcast data,
        // if current rank isn't the root, receive it
        if (rank() == root) {
            for (int i = 0; i < size(); i++) {
                if (i != rank()) {
                    send(&sbuf, 1, i);
                }
            }
        } else {
            std::cout <<  << "rank(): " << rank() << std::endl;
            recv(&rbuf, 1, rank());
        }
    }

    // In place: afterwards every rank's data[i] = sum over ranks of data[i].
    // Start simple (reduce to root + broadcast), then try ring
    // (reduce-scatter + allgather). Watch out for count % size() != 0.
    void allreduce_sum(float* data, size_t count) {
        TODO("allreduce_sum");
    }

    // ======================== YOUR CODE ENDS HERE ===========================

    // ---- Provided: setup ----
    // Rank r listens on base_port + r. For each pair i < j, rank j connects to
    // rank i and sends its rank number as a 4-byte handshake.
    Comm(int rank, int world, const std::vector<std::string>& hosts, int base_port = 29500)
        : rank_(rank), world_(world), peers_(world, -1) {
        int lfd = socket(AF_INET, SOCK_STREAM, 0);
        int one = 1;
        setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
        sockaddr_in addr{};
        addr.sin_family = AF_INET;
        addr.sin_addr.s_addr = INADDR_ANY;
        addr.sin_port = htons(base_port + rank);
        if (bind(lfd, (sockaddr*)&addr, sizeof addr) < 0) die("bind");
        if (listen(lfd, world) < 0) die("listen");

        for (int peer = 0; peer < rank; ++peer) {
            int fd = connect_retry(hosts[peer], base_port + peer);
            write_all(fd, &rank_, sizeof rank_);
            peers_[peer] = fd;
        }
        for (int i = rank + 1; i < world; ++i) {
            int fd = accept(lfd, nullptr, nullptr);
            if (fd < 0) die("accept");
            int peer;
            read_all(fd, &peer, sizeof peer);
            peers_[peer] = fd;
        }
        close(lfd);
        for (int fd : peers_)
            if (fd >= 0) setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    }
    ~Comm() { for (int fd : peers_) if (fd >= 0) close(fd); }

private:
    static int connect_retry(const std::string& host, int port) {
        addrinfo hints{}, *res;
        hints.ai_family = AF_INET;
        hints.ai_socktype = SOCK_STREAM;
        std::string ps = std::to_string(port);
        if (getaddrinfo(host.c_str(), ps.c_str(), &hints, &res) != 0) die("getaddrinfo");
        for (int attempt = 0; attempt < 200; ++attempt) {
            int fd = socket(AF_INET, SOCK_STREAM, 0);
            if (connect(fd, res->ai_addr, res->ai_addrlen) == 0) { freeaddrinfo(res); return fd; }
            close(fd);
            usleep(50 * 1000);
        }
        die("connect");
        return -1;
    }

    int rank_, world_;
    std::vector<int> peers_;
};

// ============================ Provided: tests ===============================
#define CHECK(cond, ...)                                                    \
    do { if (!(cond)) { fprintf(stderr, "[rank %d] FAIL: ", comm.rank());   \
         fprintf(stderr, __VA_ARGS__); fprintf(stderr, "\n"); return false; } } while (0)

static bool test_p2p(Comm& comm) {
    // Even ranks send to the next odd rank. With an odd world size, the last rank sits out.
    int r = comm.rank();
    if (r % 2 == 0 && r + 1 < comm.size()) {
        int v = 1000 + r;
        comm.send(&v, sizeof v, r + 1);
    } else if (r % 2 == 1) {
        int v = -1;
        comm.recv(&v, sizeof v, r - 1);
        CHECK(v == 1000 + r - 1, "p2p got %d", v);
    }
    return true;
}

static bool test_sendrecv(Comm& comm) {
    // Everyone passes a large buffer to the right. This hangs if sendrecv isn't concurrent.
    int p = comm.size(), r = comm.rank();
    if (p == 1) return true;  // no one to talk to
    size_t n = 8 << 20;  // 32 MB of floats, far larger than the TCP buffers
    std::vector<float> s(n, float(r)), d(n, -1.f);
    comm.sendrecv(s.data(), n * 4, (r + 1) % p, d.data(), n * 4, (r - 1 + p) % p);
    CHECK(d[0] == float((r - 1 + p) % p) && d[n - 1] == d[0], "sendrecv got %f", d[0]);
    return true;
}

static bool test_barrier(Comm& comm) {
    // The last rank sleeps 500 ms before entering. No rank should leave much earlier.
    // (The 400 ms threshold allows for ranks starting at slightly different times.)
    using clk = std::chrono::steady_clock;
    auto t0 = clk::now();
    if (comm.rank() == comm.size() - 1) std::this_thread::sleep_for(std::chrono::milliseconds(500));
    comm.barrier();
    double ms = std::chrono::duration<double, std::milli>(clk::now() - t0).count();
    CHECK(comm.size() == 1 || ms >= 400, "left barrier after only %.0f ms", ms);
    return true;
}

static bool test_broadcast(Comm& comm) {
    for (int root = 0; root < comm.size(); ++root) {   // every root
        std::vector<int> v(1000, comm.rank() == root ? 7 + root : -1);
        comm.broadcast(v.data(), v.size() * sizeof(int), root);
        CHECK(v[0] == 7 + root && v[999] == 7 + root, "broadcast root=%d got %d", root, v[0]);
    }
    return true;
}

static bool test_allreduce(Comm& comm) {
    int p = comm.size();
    for (size_t n : {size_t(1), size_t(p - 1 > 0 ? p - 1 : 1), size_t(1'000'003)}) {  // includes n < p
        std::vector<float> g(n);
        for (size_t i = 0; i < n; ++i) g[i] = float(comm.rank() + (i % 100));
        comm.allreduce_sum(g.data(), n);
        for (size_t i = 0; i < n; ++i) {
            float expect = float(p * (i % 100) + p * (p - 1) / 2);
            CHECK(std::fabs(g[i] - expect) < 1e-3f, "allreduce n=%zu i=%zu: %f vs %f", n, i, g[i], expect);
        }
    }
    return true;
}

static int run_rank(int rank, int world, const std::string& test) {
    std::vector<std::string> hosts(world, "127.0.0.1");
    Comm comm(rank, world, hosts);
    struct { const char* name; bool (*fn)(Comm&); } tests[] = {
        {"p2p", test_p2p}, {"sendrecv", test_sendrecv}, {"barrier", test_barrier},
        {"broadcast", test_broadcast}, {"allreduce", test_allreduce},
    };
    for (auto& t : tests) {
        if (test != "all" && test != t.name) continue;
        if (!t.fn(comm)) return 1;
        if (rank == 0) printf("  %-10s OK\n", t.name);
    }
    return 0;
}

int main(int argc, char** argv) {
    int world = argc > 1 ? atoi(argv[1]) : 4;
    std::string test = argc > 2 ? argv[2] : "all";
    printf("world=%d test=%s\n", world, test.c_str());
    fflush(stdout);
    std::vector<pid_t> kids;
    for (int r = 0; r < world; ++r) {
        pid_t pid = fork();
        if (pid == 0) std::exit(run_rank(r, world, test));
        kids.push_back(pid);
    }
    int failed = 0;
    for (pid_t pid : kids) {
        int st; waitpid(pid, &st, 0);
        failed |= !(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    }
    printf(failed ? "FAILED\n" : "PASSED\n");
    return failed;
}