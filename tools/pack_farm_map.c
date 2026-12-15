// Host-side PSP texture packer. Read the generated sheet as RGB and emit
// two indexed map tiles plus one transparent selection sprite per district.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

typedef uint8_t byte;
static byte sheet[887][1774][3], tiles[2][512][512], labels[11][64][128];
static byte palette[256][4], slots[4096];
static unsigned counts[256], sums[256][3];
static int colors;

static byte *pixel(int x, int y) {
    return &tiles[x >= 480][y][x >= 480 ? x - 480 : x];
}

static void background(int width, int height) {
    for (int y = 0; y < 436; ++y) for (int x = 0; x < 772; ++x) {
        byte *rgb = sheet[(2*y+1)*height/872][(2*x+1)*width/1544];
        int key = (rgb[0] >> 4)*256 + (rgb[1] >> 4)*16 + (rgb[2] >> 4);
        if (!slots[key]) {
            if (++colors >= 192) exit(2);
            slots[key] = colors;
        }
        int id = slots[key];
        *pixel(x,y) = id;
        ++counts[id];
        for (int c = 0; c < 3; ++c) sums[id][c] += rgb[c];
    }
    for (int i = 1; i <= colors; ++i) {
        for (int c = 0; c < 3; ++c) palette[i][c] = sums[i][c]/counts[i];
        palette[i][3] = 255;
    }
    // Two antialiasing ramps, one for the land and one for the selection.
    const int paper[2][3] = {{144,142,68}, {255,238,103}}, ink[3] = {18,23,8};
    for (int i = 192; i < 256; ++i) {
        int w = i % 32;
        for (int c = 0; c < 3; ++c)
            palette[i][c] = (ink[c]*w + paper[i>=224][c]*(31-w))/31;
        palette[i][3] = 255;
    }
}

static void label(int i, int row, int cx, int cy) {
    // Locate the ink in the supplied strip, retaining descenders.
    int l=1740, r=1370, t=row+31, b=row-31;
    for (int y=row-31; y<=row+31; ++y) for (int x=1370; x<=1740; ++x) {
        if (sheet[y][x][0] >= 140) continue;
        if (x<l) l=x;
        if (x>r) r=x;
        if (y<t) t=y;
        if (y>b) b=y;
    }
    int w=(r-l+3)/5, h=(b-t+3)/5; // half extents at 40% scale
    if (w<15 || w>52 || h<5 || h>11 || cx<30 || cx>356 || cy<80 || cy>205) exit(3);
    for (int y=-13; y<13; ++y) for (int x=-w-7; x<w+7; ++x) {
        int dx=w+7-(x<0 ? -x : x+1), dy=13-(y<0 ? -y : y+1);
        if (dx+dy<3) continue;
        byte *active=&labels[i][22+y][60+x];
        *active = dx<1 || dy<1 || dx+dy<4 ? 223 : 224;
        if (x < -w-1 || x>w || y < -h-1 || y>h) continue;
        int total=0;
        for (int sy=0; sy<5; ++sy) for (int sx=0; sx<5; ++sx)
            total += 255-sheet[(t+b+5*y+sy+1)/2][(l+r+5*x+sx+1)/2][0];
        int a=(total*31+2700)/5400;
        if (!a) continue;
        if (a>31) a=31;
        *active=224+a;
        *pixel(cx*2+x,cy*2+y)=192+a;
    }
}

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    FILE *in=fopen(argv[1],"rb");
    int width, height;
    if (!in || fread(sheet,1,sizeof sheet,in)!=sizeof sheet ||
        fscanf(in,"%d%d",&width,&height)!=2 || width!=1341 || height!=761) return 1;
    background(width,height);
    for (int i=0; i<11; ++i) {
        int row,x,y;
        if (fscanf(in,"%d%d%d",&row,&x,&y)!=3 || row<31 || row>855) return 1;
        label(i,row,x,y);
    }
    fclose(in);
    FILE *out=fopen(argv[2],"wb");
    if (!out || !fwrite(palette,sizeof palette,1,out) || !fwrite(tiles,sizeof tiles,1,out)
        || !fwrite(labels,sizeof labels,1,out)) return 1;
    return fclose(out)!=0;
}
