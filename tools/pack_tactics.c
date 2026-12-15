// Host-side packer for the two 2x tactics header sprites in member 407.
#include <stdint.h>
#include <stdio.h>

typedef uint8_t byte;
static byte sheet[1536][1024][3], tiles[2][64][512], palette[256][4];
static const int split = 452, width = 716;

static byte *pixel(int x, int y) {
    return &tiles[x >= split][y][x >= split ? x - split : x];
}

static void header(void) {
    // One 32-step coverage ramp per stock column color.
    const int paper[][3] = {{55,67,36}, {237,139,164}, {245,209,112},
                            {140,199,113}, {115,204,189}, {151,169,235}};
    for (int i = 0; i < 6; ++i) {
        int ink = i ? 16 : 255;
        for (int k = 0; k < 32; ++k) {
            byte *color = palette[i*32+k];
            for (int c = 0; c < 3; ++c)
                color[c] = ((31-k)*paper[i][c] + k*ink + 15)/31;
            color[3] = 255;
        }
    }
    for (int y = 0; y < 36; ++y) for (int x = 0; x < width; ++x) {
        int dx = x - split;
        int chip = dx >= 0 && dx < 150;
        int edge = x < 2 || x >= width-2 || y < 2 || y >= 34 ||
                   (dx >= 0 && dx <= 150 && dx % 30 >= 28) || dx == 150;
        int ramp = chip ? 1 + dx/30 : 0;
        *pixel(x,y) = edge ? 63 : ramp*32 + (y == 2 ? 4 : 0);
    }
}

static int label(FILE *in) {
    int u, v, w, h, x, y, dw, dh;
    if (fscanf(in, "%d%d%d%d%d%d%d%d", &u,&v,&w,&h,&x,&y,&dw,&dh) != 8 ||
        u < 0 || v < 0 || w < 1 || h < 1 || u+w > 1024 || v+h > 1536 ||
        x < 2 || y < 3 || dw < 1 || dh < 1 || x+dw > width-2 || y+dh > 34)
        return 0;
    byte ramp = *pixel(x,y);
    int solid = 0;
    for (int j = 0; j < dh; ++j) for (int i = 0; i < dw; ++i) {
        byte *dest = pixel(x+i,y+j);
        if (*dest != ramp || ramp % 32) return 0;
        // Sample the generated ink mask at subpixel centers before CLUT quantization.
        int coverage = 0;
        for (int b = 0; b < 8; ++b) for (int a = 0; a < 8; ++a) {
            int sx = u + (16*i+2*a+1)*w/(16*dw);
            int sy = v + (16*j+2*b+1)*h/(16*dh);
            coverage += 255 - sheet[sy][sx][0];
        }
        int level = (coverage*31+8160)/16320;
        *dest = ramp + level;
        solid += level >= 28;
    }
    return solid > dw*dh/10;
}

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    FILE *in = fopen(argv[1], "rb");
    if (!in || fread(sheet, 1, sizeof sheet, in) != sizeof sheet) return 1;
    header();
    for (int i = 0; i < 11; ++i)
        if (!label(in)) return 2;
    fclose(in);
    FILE *out = fopen(argv[2], "wb");
    if (!out || fwrite(palette, 1, sizeof palette, out) != sizeof palette ||
        fwrite(tiles, 1, sizeof tiles, out) != sizeof tiles) return 3;
    return fclose(out) != 0;
}
