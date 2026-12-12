// Restrict only this child and descendants. Inbound localhost remains available.
#include <linux/landlock.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <stdio.h>
#include <errno.h>
#include <arpa/inet.h>

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    struct landlock_ruleset_attr rule = {.handled_access_net = LANDLOCK_ACCESS_NET_CONNECT_TCP};
    int fd = syscall(SYS_landlock_create_ruleset, &rule, sizeof(rule), 0);
    if (fd < 0 || prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) ||
        syscall(SYS_landlock_restrict_self, fd, 0)) {
        perror("Landlock TCP restrictions unavailable");
        return 1;
    }
    close(fd);
    int probe = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(1),
        .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    if (connect(probe, (struct sockaddr *)&addr, sizeof(addr)) != -1 || errno != EACCES) {
        fprintf(stderr, "TCP-denial self-test failed\n");
        return 1;
    }
    close(probe);
    fprintf(stderr, "Landlock TCP connect denied (EACCES)\n");
    execvp(argv[1], argv + 1);
    perror("execvp");
    return 1;
}
