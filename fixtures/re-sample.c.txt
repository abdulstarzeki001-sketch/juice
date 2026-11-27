#include <stdio.h>
static unsigned score(unsigned x) { return x * 3u + 7u; }
int main(void) {
    unsigned values[] = {2u, 4u, 8u};
    for (unsigned i=0; i<3; ++i) printf("training %u -> %u\n",values[i],score(values[i]));
    return 0;
}
