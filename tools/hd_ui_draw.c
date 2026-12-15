typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

struct HdSprite {
    u32 signature;
    u16 source_v;
    u16 width;
    u16 height;
    u16 first_width;
    u16 source_u;
    u16 log_width;
    const u8 *first;
    const u8 *second;
    const u8 *palette;
};

#include "hd_sprite_sizes.h"

extern const struct HdSprite hd_sprites[];
extern const u32 hd_sprite_count;
extern void hd_bind(const u8 *pixels, const u8 *palette, u32 stride, u32 log_width, u32 log_height);

struct PersonName {
    u8 surname[8];
    u8 given[8];
    const char *display;
};

extern const struct PersonName hd_person_names[];
extern const u32 hd_person_name_count;

static int compare_name(const u8 *source, const u8 *expected) {
    for (int i = 0; i < 8; ++i) {
        if (source[i] != expected[i])
            return (int)source[i] - expected[i];
        if (expected[i] == 0)
            return 0;
    }
    return 0;
}

const char *hd_person_name(const u8 *surname, const u8 *given) {
    if (!surname || !given || surname[0] < 0x80 || (given[0] && given[0] < 0x80))
        return 0;
    // The build sorts by the two original byte strings, including empty
    // given names. Keep per-frame lookups logarithmic as the roster grows.
    u32 left = 0, right = hd_person_name_count;
    while (left < right) {
        u32 i = (left + right) >> 1;
        const struct PersonName *person = &hd_person_names[i];
        int cmp = compare_name(surname, person->surname);
        if (!cmp) cmp = compare_name(given, person->given);
        if (!cmp) return person->display;
        if (cmp < 0) right = i;
        else left = i + 1;
    }
    return 0;
}

static const char *script_family(const u8 *original, const u8 *given) {
    const char *display = original && given ? hd_person_name(original, given) : 0;
    if (!display)
        return (const char *)original;
    const char *last_word = display;
    for (const char *letter = display; *letter; ++letter)
        if (*letter == ' ')
            last_word = letter + 1;
    return last_word;
}

const char *hd_script_surname(u32 person) {
    const u8 *(*const surname)(u32) = (void *)0x088a0570;
    const u8 *(*const given_name)(u32) = (void *)0x088a059c;
    return script_family(surname(person), given_name(person));
}

const char *hd_manager_family(u32 manager) {
    const u8 *(*const surname)(u32) = (void *)(0x08803f40 + 0x43b40);
    const u8 *(*const given_name)(u32) = (void *)(0x08803f40 + 0x43c14);
    return script_family(surname(manager), given_name(manager));
}

const char *hd_weekly_jockey(u32 jockey) {
    const u8 *(*const surname)(u32) = (void *)(0x08804000 + 0x5cca0);
    const u8 *(*const given)(u32) = (void *)(0x08804000 + 0x5cf28);
    const char *(*const short_name)(u32) = (void *)(0x08804000 + 0x5cdf4);
    const u8 *family = surname(jockey);
    const u8 *first = given(jockey);
    const char *english = family && first ? hd_person_name(family, first) : 0;
    if (!english)
        return short_name(jockey);
    const char *last = english;
    for (const char *p = english; *p; ++p)
        if (*p == ' ')
            last = p + 1;
    return last;
}

// Only script substitutions that immediately copy their result use these
// helpers. Leave editable player names and unknown records as entered.
static const char *script_part(u32 id, u32 family, u32 first, int given) {
    const u8 *(*get_family)(u32) = (void *)(0x08804000 + family);
    const u8 *(*get_first)(u32) = (void *)(0x08804000 + first);
    const u8 *a = get_family(id), *b = get_first(id);
    const char *full = a && b ? hd_person_name(a, b) : 0;
    if (!full)
        return (const char *)(given ? b : a);
    const char *last = full;
    for (const char *p = full; *p; p++)
        if (*p == ' ')
            last = p + 1;
    if (!given)
        return last;
    static char name[32];
    unsigned n = 0;
    while (n + 1 < sizeof(name) && full + n + 1 < last) {
        name[n] = full[n];
        n++;
    }
    name[n] = 0;
    return name;
}

const char *hd_owner_family(u32 id) { return script_part(id, 0x6949c, 0x6956c, 0); }
const char *hd_owner_first(u32 id) { return script_part(id, 0x6949c, 0x6956c, 1); }
const char *hd_jockey_first(u32 id) { return script_part(id, 0x5cca0, 0x5cf28, 1); }
const char *hd_trainer_family(u32 id) { return script_part(id, 0xa3e34, 0xa407c, 0); }
const char *hd_trainer_first(u32 id) { return script_part(id, 0xa3e34, 0xa407c, 1); }
const char *hd_trainer_full(u32 id) {
    const u8 *(*family)(u32) = (void *)(0x08804000 + 0xa3e34);
    const u8 *(*first)(u32) = (void *)(0x08804000 + 0xa407c);
    const char *(*original)(u32) = (void *)(0x08804000 + 0xa4108);
    const u8 *a = family(id), *b = first(id);
    const char *full = a && b ? hd_person_name(a, b) : 0;
    return full ? full : original(id);
}
const char *hd_secretary_first(u32 id) { return script_part(id, 0x9c570, 0x9c59c, 1); }
const char *hd_staff_family(u32 id) { return script_part(id, 0x6e454, 0x6e480, 0); }
const char *hd_staff_first(u32 id) { return script_part(id, 0x6e454, 0x6e480, 1); }

// The pen is in eighths of five pixels. Rounding every advance down
// separately made narrow pairs share pixels and pulled each line left.
// Carry the current screen position's fractional part into the next step.
void hd_step_pen(short *renderer, int width) {
    int pen = renderer[14];
    int fraction = ((renderer[10] + pen) * 5) & 7;
    int advance = (8 * width + 4 - fraction) / 5;
    renderer[14] = pen + advance + renderer[18];
}

// Expanded articles no longer carry a trainer ID. Only translate an entire
// surname token when every matching roster entry agrees on the spelling.
static const char *news_family(const u8 *token) {
    const char *result = 0;
    for (u32 i = 0; i < hd_person_name_count; i++) {
        const struct PersonName *person = &hd_person_names[i];
        if (compare_name(token, person->surname))
            continue;
        const char *last = person->display;
        for (const char *p = last; *p; ++p)
            if (*p == ' ')
                last = p + 1;
        if (result) {
            unsigned j = 0;
            while (last[j] && result[j] == last[j])
                ++j;
            if (last[j] != result[j])
                return 0;
        }
        result = last;
    }
    return result;
}

static const char *translated_horse_name(const char *stock);

static const char *news_copy(const char *text, char *out, unsigned size) {
    const u8 *s = (const u8 *)text;
    unsigned n = 0;
    if (!s)
        return text;
    while (*s) {
        if (size - n < 4)
            return text;
        if (*s == 0x82 && s[1] >= 0x4f && s[1] <= 0x58) {
            out[n++] = '0' + s[1] - 0x4f;
            s += 2;
        } else if (*s == 0x81 && s[1] == 0x41) {
            out[n++] = ',';
            if (s[2] != ' ')
                out[n++] = ' ';
            s += 2;
        } else if (*s == 0x81 && s[1] == 0x5e) {
            out[n++] = ' ';
            out[n++] = '/';
            out[n++] = ' ';
            s += 2;
        } else if (*s >= 0x80) {
            const u8 *start = s;
            while (*s >= 0x80 && !(s[0] == 0x81 && (s[1] == 0x5e || s[1] == 0x41))) {
                if (*s < 0xa0 || *s >= 0xe0) {
                    if (!s[1])
                        return text;
                    s++;
                }
                s++;
            }
            unsigned len = s - start;
            const char *name = 0;
            // The article has lost the parent IDs by this point. Match
            // whole tokens against the same names as the sire tree.
            char token[37];
            if (len < sizeof(token)) {
                for (unsigned i = 0; i < len; i++)
                    token[i] = start[i];
                token[len] = 0;
                if (len <= 6)
                    name = news_family((const u8 *)token);
                if (!name) {
                    const char *horse = translated_horse_name(token);
                    if (horse != token)
                        name = horse;
                }
            }
            if (name) {
                if (n && (out[n-1] == '.' || out[n-1] == '!' || out[n-1] == '?'))
                    out[n++] = ' ';
                while (*name) {
                    if (n + 1 >= size)
                        return text;
                    out[n++] = *name++;
                }
            } else {
                if (len >= size - n)
                    return text;
                while (start != s)
                    out[n++] = *start++;
            }
        } else {
            // Separate adjacent English sentence fragments and grade codes.
            int letter = (*s >= 'A' && *s <= 'Z') || (*s >= 'a' && *s <= 'z');
            int end = n && (out[n-1] == '?' || out[n-1] == '!' ||
                (n >= 2 && out[n-1] == '.' && ((out[n-2] >= 'a' && out[n-2] <= 'z') || out[n-2] == ')')));
            if ((letter && end) ||
                (*s >= 'A' && *s <= 'Z' && n >= 2 && out[n-2] == 'G' && out[n-1] >= '1' && out[n-1] <= '3') ||
                (*s == '(' && n && out[n-1] != ' ' && s[1] == 'G'))
                out[n++] = ' ';
            int capitalize = !n || end || (n >= 3 && out[n-1] == ' ' && out[n-2] == '.' &&
                out[n-3] >= 'a' && out[n-3] <= 'z');
            out[n++] = capitalize && *s >= 'a' && *s <= 'z' ? *s - 'a' + 'A' : *s;
            ++s;
        }
    }
    out[n] = 0;
    return out;
}

const char *hd_news_trainer(u32 trainer) {
    const char *(*const original)(u32) = (void *)(0x08804000 + 0xa3f48);
    u32 (*const person_id)(u32) = (void *)(0x08804000 + 0xa3d6c);
    const u8 *(*const record)(u32) = (void *)(0x08804000 + 0x60e28);
    const char *short_name = original(trainer);
    if (!short_name || (u8)short_name[0] < 0x80 || trainer >= 511)
        return short_name;
    u32 id = person_id(trainer);
    if (id >= 1022)
        return short_name;
    const u8 *family = record(id);
    const char *name = family ? hd_person_name(family, family + 7) : 0;
    if (!name)
        return short_name;
    const char *last = name;
    for (const char *p = name; *p; ++p)
        if (*p == ' ')
            last = p + 1;
    return last;
}

void *hd_news_number(void *panel, int x, int y, const char *text) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    char out[512];
    unsigned n = 0;
    const u8 *p = (const u8 *)text;
    while (p && *p && n + 3 < sizeof(out)) {
        if (*p == 0x82 && p[1] >= 0x4f && p[1] <= 0x58) {
            out[n++] = '0' + p[1] - 0x4f;
            p += 2;
        } else if (p[0] == 0x96 && p[1] == 0x9c && !p[2] && n &&
                   out[n-1] >= '0' && out[n-1] <= '9') {
            // The source value is in ten thousands of yen. Match the
            // earnings column's thousands suffix without rounding it.
            out[n++] = '0';
            out[n++] = 'k';
            p += 2;
        } else if (*p == 0x81 && p[1] == 0x40) {
            out[n++] = ' ';
            p += 2;
        } else {
            if ((*p >= 0x81 && *p <= 0x9f) || *p >= 0xe0) {
                if (!p[1])
                    return draw(panel, x, y, text);
                out[n++] = *p++;
            }
            out[n++] = *p++;
        }
    }
    out[n] = 0;
    u32 *font = panel;
    u32 full = font[2], narrow = font[3];
    if (font[4] == 12) {
        font[2] = 12;
        font[3] = 6;
    }
    void *result = draw(panel, x, y, p && !*p ? out : text);
    font[2] = full;
    font[3] = narrow;
    return result;
}

// The stock measurement and draw are consecutive calls on the same panel.
// Wrap a separate display copy. The script formatter still owns its buffer.
static char article[3072];
static const char *article_source;

int hd_article_lines(const char *source, int cells, int full, int narrow) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    int (*const fallback)(const char *, int, int, int) = (void *)(0x08804000 + 0x378fd4);
    article_source = 0;
    if (!source || !*source || cells < 2 || news_copy(source, article, sizeof(article)) != article)
        return fallback(source, cells, full, narrow);
    int lines = 1, width = 0, blank = measure(" ", full, narrow, 0);
    char *previous = 0;
    for (char *p = article; *p;) {
        if (*p == '\n') {
            lines++;
            width = 0;
            previous = 0;
            p++;
        } else if (*p == ' ') {
            previous = p++;
            width += blank;
        } else {
            char *start = p;
            while (*p && *p != ' ' && *p != '\n')
                p++;
            char end = *p;
            *p = 0;
            int word = measure(start, full, narrow, 0);
            *p = end;
            if (word > cells * full - 2)
                return fallback(source, cells, full, narrow);
            if (previous && width + word > cells * full - 2) {
                *previous = '\n';
                lines++;
                width = 0;
            }
            previous = 0;
            width += word;
        }
    }
    article_source = source;
    return lines;
}

void *hd_article_draw(void *panel, int x, int y, const char *source) {
    void *(*const draw)(void *, int, int, const char *) = (void *)(0x08804000 + 0x1ce9c);
    return draw(panel, x, y, source && article_source == source ? article : source);
}

// Race-day Paper, reporter comments. The stock loop formats each comment
// into a 149-byte buffer, then copies at most 22 bytes into the four lines
// beside the emblem and 30 into the last two. English comments overflowed
// that buffer into the heap and were split mid-word. The buffer is enlarged
// in the executable. Here, wrap whole words by measured width, restore the
// space between joined sentences and narrow the type for long comments.
#define PAPER_LINES 6
#define PAPER_LINE_BYTES 60  // The stock line buffer holds 0x3d bytes.
static char paper_text[768];
static unsigned short paper_start[PAPER_LINES], paper_end[PAPER_LINES];
static u32 paper_font[2];
static int paper_font_saved, paper_more;

static unsigned paper_unit(const u8 *p) {
    return ((*p >= 0x81 && *p <= 0x9f) || (*p >= 0xe0 && *p <= 0xfc)) && p[1] ? 2 : 1;
}

static int paper_width(unsigned at, unsigned length, int full, int narrow) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    char run[PAPER_LINE_BYTES + 4];
    for (unsigned i = 0; i < length; i++)
        run[i] = paper_text[at + i];
    run[length] = 0;
    return measure(run, full, narrow, 0);
}

static int paper_fits(unsigned at, unsigned end, int limit, int full, int narrow) {
    return end - at <= PAPER_LINE_BYTES && paper_width(at, end - at, full, narrow) <= limit;
}

// Return the end of the longest run from `at` that fits and ends before a
// space or a double-byte character. Split a word only if it fills a line.
static unsigned paper_break(unsigned at, int limit, int full, int narrow) {
    const u8 *s = (const u8 *)paper_text;
    unsigned best = at;
    for (unsigned p = at; s[p];) {
        unsigned q = p;
        while (s[q] == ' ')
            q++;
        if (!s[q])
            break;
        if (s[q] >= 0x80)
            q += paper_unit(s + q);
        else
            while (s[q] && s[q] != ' ' && s[q] < 0x80)
                q++;
        if (!paper_fits(at, q, limit, full, narrow))
            break;
        best = p = q;
    }
    if (best == at && s[at]) {
        best = at + paper_unit(s + at);
        for (unsigned n; s[best] && s[best] != ' '; best = n) {
            n = best + paper_unit(s + best);
            if (!paper_fits(at, n, limit, full, narrow))
                break;
        }
    }
    return best;
}

static int paper_layout(int full, int narrow, int reserve) {
    unsigned at = 0;
    for (unsigned line = 0; line < PAPER_LINES; line++) {
        while (paper_text[at] == ' ')
            at++;
        paper_start[line] = at;
        // 11 or 15 stock 12-pixel cells, less the overhang allowance.
        int limit = (line < 4 ? 11 : 15) * 12 - 2;
        at = paper_break(at, line == PAPER_LINES - 1 ? limit - reserve : limit, full, narrow);
        paper_end[line] = at;
    }
    while (paper_text[at] == ' ')
        at++;
    return !paper_text[at];
}

static void paper_copy(const char *text) {
    const u8 *s = (const u8 *)text;
    unsigned n = 0;
    while (s && *s && n + 4 < sizeof(paper_text)) {
        // Counts such as the number of other marked runners are full width.
        if (*s == 0x82 && s[1] >= 0x4f && s[1] <= 0x58) {
            paper_text[n++] = '0' + s[1] - 0x4f;
            s += 2;
            continue;
        }
        if (*s >= 0x80) {
            unsigned unit = paper_unit(s);
            for (unsigned i = 0; i < unit; i++)
                paper_text[n++] = *s++;
            continue;
        }
        if (*s == ' ' && (!n || paper_text[n-1] == ' ')) {
            s++;
            continue;
        }
        // The comment joins separate script rows, each a complete sentence.
        char before = n >= 2 ? paper_text[n-2] : 0, end = n ? paper_text[n-1] : 0;
        int letter = (*s >= 'A' && *s <= 'Z') || *s == '"';
        int stop = end == '!' || end == '?' || (end == '.' &&
            ((before >= 'a' && before <= 'z') || (before >= '0' && before <= '9') ||
             before == '.' || before == ')'));
        if (letter && stop)
            paper_text[n++] = ' ';
        paper_text[n++] = *s++;
    }
    paper_text[n] = 0;
}

const char *hd_paper_line(char *line, const char *text, unsigned index, u32 *panel) {
    if (index == 0) {
        paper_copy(text);
        if (!paper_font_saved) {
            paper_font[0] = panel[2];
            paper_font[1] = panel[3];
            paper_font_saved = 1;
        }
        // One narrower step stays legible. Thin letters drop out below it.
        int full = paper_font[0], narrow = paper_font[1];
        if (!paper_layout(full, narrow, 0) && narrow > 5) {
            narrow = 5;
            full = (paper_font[0] * narrow + paper_font[1] / 2) / paper_font[1];
        }
        int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
        paper_more = !paper_layout(full, narrow, 0) &&
            !paper_layout(full, narrow, measure("...", full, narrow, 0));
        panel[2] = full;
        panel[3] = narrow;
    }
    unsigned n = 0;
    if (index < PAPER_LINES)
        for (unsigned i = paper_start[index]; i < paper_end[index] && n < PAPER_LINE_BYTES; i++)
            line[n++] = paper_text[i];
    if (index == PAPER_LINES - 1 && paper_more)
        for (const char *dots = "..."; *dots && n < PAPER_LINE_BYTES; )
            line[n++] = *dots++;
    line[n] = 0;
    return text;
}

// Called after the sixth line. Restore the panel type for the next reporter
// and the drawing that follows the comment.
void hd_paper_done(u32 *panel) {
    if (paper_font_saved) {
        panel[2] = paper_font[0];
        panel[3] = paper_font[1];
        paper_font_saved = 0;
    }
}

int hd_news_width(const char *name) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    return (8 * measure(name, 12, 6, 0) + 2) / 5;
}

int hd_news_path(char *path) {
    // The game joins up to three parts in a 128-byte stack buffer.
    // Measure the display copy in native pixels, then return layout units.
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    char display[128];
    const u8 *p = (const u8 *)path;
    static const u8 repeated[] = "Record\x81\x7cRecords\x81\x7c";
    unsigned n = 0;
    while (repeated[n] && repeated[n] == p[n])
        ++n;
    if (!repeated[n])
        p += 8;
    n = 0;
    while (*p && n + 3 < sizeof(display)) {
        if (*p == 0x81 && p[1] == 0x7c) {
            display[n++] = ' ';
            display[n++] = '/';
            display[n++] = ' ';
            p += 2;
        } else {
            if (((*p >= 0x81 && *p <= 0x9f) || *p >= 0xe0) && p[1])
                display[n++] = *p++;
            display[n++] = *p++;
        }
    }
    if (!*p) {
        display[n] = 0;
        for (unsigned i = 0; i <= n; ++i)
            path[i] = display[i];
    }
    return (8 * measure(path, 10, 6, 0) + 4) / 5;
}

void *hd_record_value(void *panel, int x, int y, const char *value) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    char out[48];
    while (value && *value == ' ')
        ++value;
    unsigned n = 0;
    while (value && n < 24 && value[n] >= '0' && value[n] <= '9') {
        out[n] = value[n];
        ++n;
    }
    if (n && ((u8)value[n] == 0x87 || value[n] == 'w' || value[n] == 'r')) {
        const char *suffix = value + n;
        if ((u8)suffix[0] == 0x87 && suffix[1] == 0x73 && !suffix[2])
            suffix = "kg";
        out[n++] = ' ';
        while (*suffix && n + 1 < sizeof(out))
            out[n++] = *suffix++;
        out[n] = 0;
        if (!*suffix)
            value = out;
    }
    return draw(panel, x, y, value);
}

const char *hd_news_grade(u32 race) {
    const u8 *(*const grade)(u32) = (void *)(0x08804000 + 0x76aec);
    const u8 *s = grade(race);
    if (s && s[0] == 0x82 && s[1] == 0x66 && s[2] == 0x87 && !s[4]) {
        if (s[3] == 0x54) return "G1";
        if (s[3] == 0x55) return "G2";
        if (s[3] == 0x56) return "G3";
    }
    if (s && s[0] == 0x82 && s[1] == 0x6e && s[2] == 0x82 && s[3] == 0x6f && !s[4])
        return "Open";
    return (const char *)s;
}

struct EnglishName {
    const char *source;
    const char *english;
};

extern const struct EnglishName hd_farm_names[25], hd_sire_lines[60];
extern const struct EnglishName hd_breeder_names[224];
extern const struct EnglishName hd_course_record_names[];
extern const u32 hd_course_record_count;
extern const u32 hd_dictionary_starts[11];
extern const u8 hd_dictionary_order[236];

u32 hd_dictionary_list_start(u32 group, u32 position) {
    return hd_dictionary_starts[group] + position;
}

u32 hd_dictionary_selection(u32 group, u32 position) {
    return hd_dictionary_order[hd_dictionary_list_start(group, position)];
}

const char *hd_dictionary_label(u32 position) {
    const char *const *stock = (const char *const *)0x08c933ac;
    return stock[hd_dictionary_order[position]];
}

int hd_dictionary_wrap(u32 width, u32 glyph, const u8 *following) {
    int (*const stock_break)(u32, u32) = (void *)0x08a8980c;
    u32 (*const advance)(u32, u32, u32) = (void *)0x08c28478;
    if (glyph == ' ') {
        while (*following > ' ' && *following <= '~') {
            width += advance(*following++, 11, 7);
            if (width > 545)
                return 1;
        }
    }
    return stock_break(width, glyph);
}

extern const u16 hd_bio_order[1474], hd_bio_inverse[1474], hd_bio_counts[10];
extern const char *const hd_bio_names[1474][3];

u32 hd_bio_init(u32 *panel, u32 original) {
    u32 start = 0;
    for (u32 group = 0; group < 10; ++group) {
        panel[0x25a8 / 4 + group] = start;
        panel[0x25d0 / 4 + group] = hd_bio_counts[group];
        start += hd_bio_counts[group];
    }
    return original < 1474 ? hd_bio_inverse[original] : original;
}

const char *hd_bio_name(u32 i) { return hd_bio_names[i][0]; }
const char *hd_bio_sire(u32 i) { return hd_bio_names[i][1]; }
const char *hd_bio_dam(u32 i) { return hd_bio_names[i][2]; }

// Only the menu is alphabetical. Keep all PH_HD lookups in original order.
u32 hd_bio_model(u32 i) {
    u32 (*const model)(u32) = (void *)0x088521d8;
    return model(hd_bio_order[i]);
}

u32 hd_bio_sex(u32 i) {
    u32 (*const sex)(u32) = (void *)0x08852194;
    return sex(hd_bio_order[i]);
}

u32 hd_bio_article(u32 i) {
    u32 (*const article)(u32) = (void *)0x08852318;
    return article(hd_bio_order[i]);
}

u32 hd_bio_race(u32 i, u32 slot) {
    u32 (*const race)(u32, u32) = (void *)0x08852368;
    return race(hd_bio_order[i], slot);
}

const char *hd_bio_win(u32 i, u32 slot, u32 *box) {
    const char *(*const win)(u32, u32) = (void *)0x08852410;
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    u32 left = slot & ~1u;
    u32 two_rows = hd_bio_race(i, 2) < 0xac3;
    box[0] = 438;
    box[1] = 140 + 24 * (two_rows ? slot / 2 : slot);
    box[2] = 109;
    if (two_rows && hd_bio_race(i, left + 1) < 0xac3) {
        // Divide the row in proportion to actual text widths, reserving a gutter.
        u32 a = measure(win(hd_bio_order[i], left), 12, 8, 0);
        u32 b = measure(win(hd_bio_order[i], left + 1), 12, 8, 0);
        u32 split = 104 * (a + 3) / (a + b + 6);
        if (split < 18) split = 18;
        if (split > 86) split = 86;
        if (slot & 1) box[0] += (split + 5) * 8 / 5;
        box[2] = (slot & 1) ? 104 - split : split;
    }
    return win(hd_bio_order[i], slot);
}

const u8 *hd_bio_pages(void *messages, u32 id, u8 *panel) {
    const u8 *(*const get)(void *, u32, u32) = (void *)0x0883739c;
    u32 (*const advance)(u32, u32, u32) = (void *)0x08c28478;
    const u8 *text = get(messages, id, 5);
    // Four articles use a stock glyph for the first half of "gelding".
    // Keep the command in the archive and localize its expansion here.
    if (id == 56079 || id == 57015 || id == 51013 || id == 49097) {
        static u8 expanded[2048];
        u32 used = 0;
        for (const u8 *p = text; *p; ++p) {
            if (used + 8 >= sizeof(expanded)) return text;
            if (*p == '{') {
                while (*p && *p != '}') ++p;
                if (!*p) return text;
                for (const char *s = "gelding"; *s; ++s) expanded[used++] = *s;
            } else expanded[used++] = *p;
        }
        expanded[used] = 0;
        text = expanded;
    }
    for (const u8 *p = text; *p; ++p)
        if (*p >= 128)
            return text;  // Stock multibyte line-breaking rules.

    // The panel owns nine 1001-byte buffers, with seven lines per page.
    const u8 *p = text;
    u32 page = 0, line = 0, used = 0;
    u8 *out = panel + 0x48;
    while (*p) {
        while (*p == ' ' || *p == '\r') ++p;
        if (!*p) break;
        const u8 *end = p, *space = 0;
        u32 width = 0;
        while (*end && *end != '\n' && *end != '\r') {
            if (*end == ' ') space = end;
            width += advance(*end, 10, 7);
            if (width > 238) {
                if (space) end = space;
                break;
            }
            ++end;
        }
        if (line == 7) {
            if (++page == 9) return text;
            out[used] = 0;
            out += 1001;
            used = line = 0;
        }
        if (used + (end - p) + (line != 0) > 1000) return text;
        if (line++) out[used++] = '\n';
        while (p < end) out[used++] = *p++;
        if (*p == '\n') ++p;
    }
    out[used] = 0;
    *(u32 *)(panel + 0x40) = 0;
    *(u32 *)(panel + 0x44) = page + 1;
    return 0;
}

static const char *named_record(const char *stock, const struct EnglishName *record) {
    for (const char *expected = record->source; *expected == *stock; ++expected, ++stock)
        if (!*expected)
            return record->english;
    return 0;
}

static u8 owner_ascii(u8 first, u8 second);

// Auto and voice suggestions have exact Latin spellings. Deleting a cell
// or adding a custom prefix can invalidate that pair. Spell the remaining
// cells only for display, never back into the nine-cell save field.
static const char *horse_cells(const char *source) {
    static const char sounds[][4] = {
        "a","a","i","i","u","u","e","e","o","o",
        "ka","ga","ki","gi","ku","gu","ke","ge","ko","go",
        "sa","za","shi","ji","su","zu","se","ze","so","zo",
        "ta","da","chi","ji","","tsu","zu","te","de","to","do",
        "na","ni","nu","ne","no",
        "ha","ba","pa","hi","bi","pi","fu","bu","pu",
        "he","be","pe","ho","bo","po","ma","mi","mu","me","mo",
        "ya","ya","yu","yu","yo","yo","ra","ri","ru","re","ro",
        "wa","wa","wi","we","wo","n","vu","ka","ke"
    };
    static char slots[5][38];
    static unsigned slot;
    const u8 *s = (const u8 *)source;
    if (!s || !*s) return source;
    // Some stock components supply a joining space of their own. Only
    // normalize the finished display string, preserving saved spellings.
    while (*s && *s < 128) {
        if (*s == ' ' && (s == (const u8 *)source || !s[1] || s[1] == ' ')) break;
        ++s;
    }
    if (!*s) return source;
    s = (const u8 *)source;
    char *out = slots[slot];
    unsigned n = 0, double_next = 0;
    while (*s) {
        if (*s < 128) {
            if (n >= 37) return source;
            if (*s == ' ' && (!n || out[n-1] == ' ')) { ++s; continue; }
            out[n++] = *s++;
            continue;
        }
        if (n > 32) return source;
        if (!s[1]) return source;
        unsigned code = s[0] * 256 + s[1];
        u8 ch = owner_ascii(*s, s[1]);
        s += 2;
        if (ch) {
            out[n++] = ch;
            continue;
        }
        if (code == 0x815b) {
            if (!n) return source;
            char vowel = out[n-1] | 32;
            if (vowel == 'a' || vowel == 'i' || vowel == 'u' || vowel == 'e' || vowel == 'o')
                out[n++] = vowel;
            continue;
        }
        // Circled numbers disambiguate readings in the voice dictionary.
        // Unlike the actual Roman numeral II, they are never spoken.
        if (code >= 0x8740 && code <= 0x8749) continue;
        if (code < 0x8340 || code == 0x837f || code > 0x8396) {
            const char *word;
            switch (code) {
                case 0x8755: word = "II"; break;
                case 0x91e6: word = "dai"; break;
                case 0x88ea: case 0x88eb: word = "ichi"; break;
                case 0x93f1: case 0x93f3: word = "ni"; break;
                case 0x8e4f: case 0x8e51: word = "san"; break;
                case 0x8e6c: word = "yon"; break;
                case 0x8cdc: word = "go"; break;
                case 0x985a: word = "roku"; break;
                case 0x8eb5: word = "nana"; break;
                default: return source;
            }
            while (*word) out[n++] = *word++;
            continue;
        }
        if (code == 0x8362 && *s) { double_next = 1; continue; }
        const char *syllable = code == 0x8362 ? "tsu" : sounds[code - 0x8340 - (code > 0x837f)];
        if (n >= 2 && code <= 0x8348 && !(code & 1) && out[n-1] == 'u' &&
                (out[n-2] == 'v' || out[n-2] == 'f')) --n;
        if (n >= 2 && out[n-1] == 'i' && (code == 0x8383 || code == 0x8385 || code == 0x8387)) {
            --n;
            if ((out[n-1] | 32) == 'h' || (out[n-1] | 32) == 'j') ++syllable;
        }
        if (double_next) out[n++] = *syllable;
        double_next = 0;
        while (*syllable) out[n++] = *syllable++;
    }
    if (n && out[n-1] == ' ') --n;
    if (!n) return source;
    // Capitalize romanized kana, but keep the case the player typed.
    if ((u8)source[0] != 0x82 && out[0] >= 'a' && out[0] <= 'z') out[0] -= 32;
    out[n] = 0;
    slot = slot == 4 ? 0 : slot + 1;
    return out;
}

static const char *translated_horse_name(const char *stock) {
    if (!stock || !*stock)
        return stock;
    for (u32 index = 0; index < hd_course_record_count; ++index) {
        const char *english = named_record(stock, &hd_course_record_names[index]);
        if (english)
            return english;
    }
    return stock;
}

const char *hd_news_style(u32 style) {
    const char *(*const get_style)(u32) = (void *)(0x08804000 + 0xa2e9c);
    const char *label = get_style(style);
    const struct EnglishName late = {"Deep Close", "Late"};
    return label && named_record(label, &late) ? late.english : label;
}

const char *hd_clean_heading(const char *text, u32 return_address) {
    static char heading[512];
    if (!text || !*text)
        return text;
    u32 caller = return_address - 0x08803f48;
    if (caller == 0xd9270 || caller == 0xd97fc) {
        // The alternate results page has 42 native pixels for run style.
        // Keep the original long versions for the other B01.012 callers.
        static const struct EnglishName styles[] = {
            {"Led, hung on", "Led, held"}, {"Led, all out", "Led, hard"},
            {"Pressed, won", "Press win"}, {"Tracked, ran on", "Stalk gain"},
            {"Tracked, faded", "Stalk fade"}, {"Tracked, spent", "Stalk tire"},
            {"Midfield surge", "Mid burst"}, {"Midfield gain", "Mid gain"},
            {"Midfield flat", "Mid flat"}, {"Midfield spent", "Mid tired"},
            {"Gained late", "Closed"}, {"No late kick", "No kick"},
            {"Stayed back", "Held back"},
        };
        for (unsigned i = 0; i < sizeof(styles) / sizeof(styles[0]); ++i)
            if (named_record(text, styles + i))
                return styles[i].english;
    }
    if (caller == 0x36e358) {
        static const struct EnglishName fields[] = {
            {"Rank", "No."}, {"Win Rate", "Win Rt"}, {"Top 2 Rate", "Top 2"},
            {"Pedigree Score", "Pedigree"}, {"Race Score", "Race Pts"},
            {"Gr. Wins", "Gr. W"}, {"All Wins", "Total W"},
        };
        for (unsigned i = 0; i < sizeof(fields) / sizeof(fields[0]); ++i)
            if (named_record(text, fields + i))
                return fields[i].english;
    }
    if (caller == 0x36f080 || caller == 0x38b514 || caller == 0x3787fc)
        return news_copy(text, heading, sizeof(heading));
    if (caller == 0x3745b0) {
        // This column is already headed "Farm". Use the same short form
        // even for entries which would fit with the suffix.
        unsigned n = 0;
        while (text[n] && n < 63)
            n++;
        const struct EnglishName farm = {" Farm", ""};
        if (n > 5 && named_record(text + n - 5, &farm)) {
            for (unsigned i = 0; i < n - 5; i++)
                heading[i] = text[i];
            heading[n - 5] = 0;
            return heading;
        }
    }
    if ((u8)text[0] >= 0x80) {
        const char *english = translated_horse_name(text);
        if (english != text)
            return english;
        if (caller == 0x374a0c || caller == 0x3763b8) {
            const char *family = news_family((const u8 *)text);
            if (family)
                return family;
        }
    }
    return text;
}

const char *hd_card_class(u32 grade, u32 domestic) {
    const char *(*const lookup)(u32, u32) = (void *)(0x08804000 + 0xa2588);
    const char *label = lookup(grade, domestic);
    const struct EnglishName open = {"\x82\x6e\x82\x6f", "OP"};
    return label && named_record(label, &open) ? open.english : label;
}

const char *hd_roster_class(u32 horse) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x530b0);
    const char *label = lookup(horse);
    static const struct EnglishName classes[] = {
        {"5 Million Yen Class", "5M yen"},
        {"10 Million Yen Class", "10M yen"},
        {"16 Million Yen Class", "16M yen"},
    };
    for (u32 i = 0; label && i < sizeof(classes) / sizeof(classes[0]); ++i) {
        const char *shorter = named_record(label, &classes[i]);
        if (shorter)
            return shorter;
    }
    return label;
}

void hd_results_font(u32 *panel) {
    panel[2] = panel[4] = 13;
    panel[3] = 7;
}

// Graph-only abbreviations. Other screens can keep their full course names.
const char *hd_training_course(u32 track) {
    const char *(*const course)(u32) = (void *)(0x08804000 + 0xa2718);
    return track == 2 ? "Miho Wood" : track == 6 ? "Ritto Wood" : course(track);
}

const char *hd_training_effort(u32 effort) {
    const char *(*const label)(u32) = (void *)(0x08804000 + 0xa2744);
    switch (effort) {
        case 4: return "Max Effort";
        case 6: return "Full Drive";
        case 7: return "Late Push";
        case 8: return "Faded Late";
        default: return label(effort);
    }
}

const char *hd_farm_grade(u32 grade) {
    const char *(*const label)(u32) = (void *)(0x08804000 + 0xa283c);
    static const char grades[][2] = {"E", "D", "C", "B", "A", "S"};
    return grade < 6 ? grades[grade] : label(grade);
}

const char *hd_training_grade(u32 grade) {
    const char *(*const label)(u32) = (void *)(0x08804000 + 0xa27e4);
    static const char grades[][2] = {"D", "C", "B", "A", "S"};
    return grade < 5 ? grades[grade] : label(grade);
}

const char *hd_training_partner(u32 horse, u32 week) {
    // The original lookup also feeds an internal name comparison. Request
    // Latin only here, using both parts recorded at the time of the workout.
    u32 (*const part)(u32, u32, u32) = (void *)(0x08804000 + 0xa8d60);
    const char *(*const name)(const u16 *, u32) = (void *)(0x08804000 + 0xba220);
    const u16 ids[2] = {part(horse, week, 0), part(horse, week, 1)};
    const char *latin = name(ids, 1);
    return horse_cells(translated_horse_name(latin && *latin ? latin : name(ids, 0)));
}

void hd_region(void *panel, u32 x, u32 y, const char *name) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    void (*const print)(void *, int, int, const char *) = (void *)0x08820e9c;
    int width = measure(name, 16, 10, 0);
    print(panel, (int)x + 32 - (width * 4 + 2) / 5, y, name);
}

extern const char *const hd_trophies[];

const char *hd_trophy_title(u32 slot) {
    return slot < 81 ? hd_trophies[slot] : "";
}

const char *hd_sire_tree_name(u32 id) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x9cc08);
    return translated_horse_name(lookup(id));
}

const char *hd_results_race(u32 race) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x75854);
    const char *label = lookup(race);
    static const struct EnglishName forms[] = {
#include "hd_results_races.h"
    };
    for (u32 i = 0; label && i < sizeof(forms) / sizeof(forms[0]); ++i) {
        const char *result = named_record(label, &forms[i]);
        if (result)
            return result;
    }
    return label;
}

void hd_results_surface(void *panel, int x, int y, const char *surface) {
    void (*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    draw(panel, x, y, surface[0] == 'T' ? "T" : surface[0] == 'D' ? "D" : surface);
}

// HR_HN is sorted by the packed Japanese bytes. Each pair of offsets
// brackets a Japanese component, followed by its Latin spelling.
static int record_part(const u8 *key, unsigned len, const u32 *offsets,
                       const u8 *data, unsigned count) {
    unsigned lo = 0, hi = count;
    while (lo < hi) {
        unsigned mid = lo + (hi - lo) / 2;
        unsigned pos = offsets[2 * mid], size = offsets[2 * mid + 1] - pos;
        unsigned i = 0;
        while (i < len && i < size && key[i] == data[pos + i]) ++i;
        if (i == len && i == size) return (int)mid;
        if (i == size || (i < len && key[i] > data[pos + i])) lo = mid + 1;
        else hi = mid;
    }
    return -1;
}

// A newly set course record stores up to 14 packed cells, without IDs.
// Prefer an exact component, then the longest prefix with an exact suffix.
static int record_parts(const u8 *key, const u32 *offsets, const u8 *data,
                        unsigned count, u16 ids[2]) {
    unsigned len = 0;
    while (len < 14 && key[len]) ++len;
    for (unsigned split = len; split; --split) {
        int first = record_part(key, split, offsets, data, count);
        if (first < 0) continue;
        int last = split == len ? 0xffff :
                   record_part(key + split, len - split, offsets, data, count);
        if (last < 0) continue;
        ids[0] = first;
        ids[1] = last;
        return 1;
    }
    return 0;
}

const char *hd_course_record_name(u32 record) {
    const char *(*const lookup)(u32) = (void *)0x0889861c;
    const char *(*const name)(const u16 *, u32) = (void *)(0x08804000 + 0xba220);
    const char *stock = lookup(record);
    const char *known = translated_horse_name(stock);
    if (known != stock || !stock || !*stock) return known;
    const u8 *p = (const u8 *)stock;
    while (*p && *p < 128) ++p;
    if (!*p) return stock;
    // Same read-only pointers as the stock record and component getters.
    const u8 *state = *(const u8 *const *)(0x08804000 + 0x484588);
    unsigned count = *(const u16 *)(0x08804000 + 0x486890);
    const u32 *offsets = *(const u32 *const *)(0x08804000 + 0x486894);
    const u8 *data = *(const u8 *const *)(0x08804000 + 0x486898);
    u16 ids[2];
    if (state && offsets && data && record < 352 && count == 15846 &&
        record_parts(state + 0x2b8300 + 16 * record, offsets, data, count, ids)) {
        const char *latin = name(ids, 1);
        if (latin && *latin) return horse_cells(latin);
    }
    return horse_cells(stock);
}

// Keep the original search/sort keys. Translate only calls that draw a name.
const char *hd_legend_horse(u32 id) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x2c8a74);
    return translated_horse_name(lookup(id));
}

const char *hd_legend_sire(u32 id) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x2c8b50);
    return translated_horse_name(lookup(id));
}

const char *hd_legend_dam(u32 id) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x2c8c2c);
    return translated_horse_name(lookup(id));
}

const char *hd_horse_display_name(u32 horse, u32 latin) {
    const char *(*const lookup)(u32, u32) = (void *)0x08843858;
    const char *stock = lookup(horse, latin);
    const struct EnglishName sweet_angelet = {"Suito Anjule", "Sweet Angelet"};
    const char *english = stock && horse == 0x806 ? named_record(stock, &sweet_angelet) : 0;
    return english ? english : horse_cells(stock);
}

// Only the player's domestic farm (25) uses the Ranch/Farm prompt.
// Other records rely on the original composite spellings for name lookup.
const char *hd_farm_display_name(const char *base, u32 suffix, u32 mode) {
    char *(*const join)(const char *, u32, u32) = (void *)(0x08803f40 + 0x5c56c);
    const char *(*const farm_base)(u32) = (void *)(0x08803f40 + 0x4c084);
    char *out = join(base, suffix, mode);
    if ((suffix != 1 && suffix != 2) || base != farm_base(25) || !*base) return out;
    // The game rotates four 23-byte display buffers. Six double-byte
    // characters, one space, Ranch and a terminator use 19 bytes.
    unsigned n = 0;
    while (n < 12 && base[n]) ++n;
    if (base[n]) return out;
    if (base[n - 1] != ' ') out[n++] = ' ';
    const char *ending = mode == 2 ? (suffix == 1 ? "R" : "F")
                                   : (suffix == 1 ? "Ranch" : "Farm");
    while (*ending) out[n++] = *ending++;
    out[n] = 0;
    return out;
}

static const char *breeder_name(u32 farm, const char *stock) {
    if (stock && farm >= 30 && farm < 254) {
        const char *english = named_record(stock, &hd_breeder_names[farm - 30]);
        if (english)
            return english;
    }
    return stock;
}

const char *hd_stallion_farm(u32 farm) {
    const char *(*const lookup)(u32) = (void *)0x08850134;
    const char *stock = lookup(farm);
    const char *english = stock && farm < 25 ? named_record(stock, &hd_farm_names[farm]) : 0;
    return english ? english : breeder_name(farm, stock);
}

const char *hd_auction_farm(u32 farm) {
    const char *(*const lookup)(u32) = (void *)0x088500f0;
    const char *stock = lookup(farm);
    if (!stock)
        return stock;
    for (unsigned index = 0; index < sizeof(hd_farm_names) / sizeof(hd_farm_names[0]); ++index) {
        const char *english = named_record(stock, &hd_farm_names[index]);
        if (english)
            return english;
    }
    return breeder_name(farm, stock);
}

const char hd_auctioneer_name[] = "Auctioneer";
const char hd_factors_off[] = "Off";
const char hd_auction_bid[] = "Bid";
const char hd_auction_withdraw[] = "Withdraw";
const char hd_auction_buy_now[] = "Buy Now";
const char hd_racehorse_foal_format[] = "%s '%02d";
const char hd_racehorse_record_format[] = "Starts %d Wins %d";

void hd_draw_auction_bidder(void *panel, int x, int y, const char *name) {
    static const struct EnglishName bidders[] = {
        {"\x83\x41\x83\x8b\x83\x74\x83\x40\x83\x93", "Alphan"},
        {"\x89\x50\x88\xe4\x97\x6d\x8e\xf5", "Hirotoshi Usui"},
    };
    for (unsigned i = 0; i < sizeof(bidders) / sizeof(bidders[0]); ++i) {
        const char *english = named_record(name, &bidders[i]);
        if (english) {
            name = english;
            break;
        }
    }
    void (*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    draw(panel, x, y, name);
}

static const char *foal_display_year(const char *stock);

const char *hd_foal_name(u32 horse, u32 mode, u32 flags) {
    const char *(*const stock)(u32, u32, u32) = (void *)(0x08804000 + 0x7359c);
    int (*const historic)(u32) = (void *)(0x08804000 + 0x74c2c);
    u32 (*const historic_id)(u32) = (void *)(0x08804000 + 0x74b4c);
    const char *(*const starred)(u32, u32) = (void *)(0x08804000 + 0x6eb7c);
    // Preserve the dam/year format for unnamed foals. Select the Latin
    // spelling only for historical foals displayed in these two widgets.
    if (mode <= 1 && historic(horse))
        return starred(historic_id(horse), 1);
    return foal_display_year(stock(horse, mode, flags));
}

const char *hd_farm_runner(u32 horse) {
    const char *(*const lookup)(u32, u32) = (void *)(0x08804000 + 0x560c0);
    const char *latin = lookup(horse, 1);
    return horse_cells(translated_horse_name(latin && *latin ? latin : lookup(horse, 0)));
}

const char *hd_marked_runner(u32 horse) {
    // The game rotates five 31-byte buffers here. Allow a two-byte
    // origin glyph and the terminator. Preserve long custom spellings.
    const char *(*const stock)(u32) = (void *)(0x08804000 + 0x56248);
    const char *name = hd_farm_runner(horse);
    if (name) {
        for (unsigned i = 0; i <= 28; ++i)
            if (!name[i])
                return name;
    }
    return stock(horse);
}

const char *hd_bred_horse(u32 horse) {
    const char *(*const lookup)(u32) = (void *)0x0885a248;
    const char *stock = lookup(horse);
    const struct EnglishName meiner_louvre = {
        "\x83\x7d\x83\x43\x83\x6c\x83\x8b\x83\x8b\x81\x5b\x83\x75\x83\x8b",
        "Meiner Louvre",
    };
    const char *english = stock ? named_record(stock, &meiner_louvre) : 0;
    return english ? english : hd_farm_runner(horse);
}

const char *hd_foal_sex(u32 sex) {
    const char *(*const lookup)(u32) = (void *)0x088a6458;
    const char *stock = lookup(sex);
    if (stock && stock[0] == 'F' && stock[1] == 0)
        return "Filly";
    if (stock && stock[0] == 'M' && stock[1] == 0)
        return "Colt";
    return stock;
}

static void foal_year(char *suffix, unsigned year) {
    suffix[0] = ' ';
    suffix[1] = '\'';
    suffix[2] = '0' + year / 10 % 10;
    suffix[3] = '0' + year % 10;
    suffix[4] = 0;
}

const char *hd_foal_title(u32 horse, u32 latin) {
    const char *(*const lookup)(u32, u32) = (void *)0x0885a550;
    const char *stock = lookup(horse, 1);
    if (!stock || !*stock) stock = lookup(horse, latin);
    return foal_display_year(horse_cells(stock));
}

static const char *foal_display_year(const char *stock) {
    static char title[64];
    if (!stock)
        return stock;
    unsigned length = 0;
    while (length + 3 < sizeof(title) && stock[length])
        ++length;
    if (length < 2 || stock[length])
        return stock;
    unsigned suffix_length = 2;
    unsigned tens = (u8)stock[length - 2] - '0';
    unsigned ones = (u8)stock[length - 1] - '0';
    if (length >= 4 && (u8)stock[length - 4] == 0x82 && (u8)stock[length - 2] == 0x82) {
        suffix_length = 4;
        tens = (u8)stock[length - 3] - 0x4f;
        ones = (u8)stock[length - 1] - 0x4f;
    }
    if (tens > 9 || ones > 9)
        return stock;
    unsigned end = length - suffix_length;
    for (unsigned i = 0; i < end; ++i)
        title[i] = stock[i];
    foal_year(title + end, 10 * tens + ones);
    return title;
}

const char *hd_stallion_line(u32 line) {
    if (line == 150)
        return "-";
    const char *(*const lookup)(u32) = (void *)0x08846dc0;
    const char *stock = lookup(line);
    const char *english = stock && line < 60 ? named_record(stock, &hd_sire_lines[line]) : 0;
    return english ? english : stock;
}

static u32 fit_font(const char *text, int full, int narrow, int height, int limit) {
    int size = narrow;
    int wide = full;
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    if (text) {
        while (size > 1 && measure(text, wide, size, 0) > limit) {
            --size;
            wide = (full * size + narrow / 2) / narrow;
        }
    }
    // Width is constrained by the column. Keep the row's height and baseline
    // even when the player's name needs narrower advances.
    return (u32)height << 16 | (u32)wide << 8 | (u32)size;
}

u32 hd_roster_name_size(const char *text, int full, int narrow, int width) {
    // The list lays out columns in 5/8-width units. The text measurement
    // already uses screen pixels. Keep a six-pixel gutter including overhang.
    return fit_font(text, full, narrow, 16, (width + 16) * 5 / 8 - 6);
}

static void draw_fitted_cell(u8 *renderer, const char *text, int flags, u32 fit) {
    void (*const draw)(u8 *, const char *, int) = (void *)(0x08804000 + 0x4265a8);
    const u8 full = renderer[32], narrow = renderer[33], height = renderer[34];
    renderer[32] = fit >> 8;
    renderer[33] = fit;
    renderer[34] = fit >> 16;
    draw(renderer, text, flags);
    renderer[32] = full;
    renderer[33] = narrow;
    renderer[34] = height;
}

void hd_draw_roster_horse(u8 *renderer, const char *text, int flags) {
    int (*const mode)(void) = (void *)(0x08804000 + 0xb3c04);
    // Mode 15 is the gift list. Other modes can reserve a leading mark.
    draw_fitted_cell(renderer, text, flags, mode() == 15 ? fit_font(text, 15, 10, 16, 136)
                                                        : fit_font(text, 12, 8, 16, 88));
}

void hd_card_status(u8 *renderer, const char *text, int flags) {
    draw_fitted_cell(renderer, text, flags, fit_font(text, 15, 9, 16, 58));
}

static void roster_race(u8 *renderer, int flags, const char *text, int width) {
    void (*const draw)(u8 *, int, const char *) = (void *)(0x08804000 + 0x425564);
    const u32 fit = fit_font(text, 12, 8, 16, width);
    renderer[32] = fit >> 8;
    renderer[33] = fit;
    renderer[34] = 16;
    draw(renderer, flags, text);
}

void hd_next_race(u8 *renderer, int flags, const char *text) {
    roster_race(renderer, flags, text, 116);
}

void hd_last_race(u8 *renderer, int flags, const char *text) {
    roster_race(renderer, flags, text, 88);
}

const char *hd_sale_label(u32 sale) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0xa24dc);
    const char *text = lookup(sale);
    static const struct EnglishName forms[] = {
        {"Domestic Auction", "JP Auction"}, {"Overseas Auction", "Int'l Sale"},
        {"Cash Transfer", "Cash Sale"}, {"Private Deal", "Private"}
    };
    for (unsigned i = 0; text && i < sizeof(forms) / sizeof(forms[0]); ++i) {
        const char *shorter = named_record(text, &forms[i]);
        if (shorter)
            return shorter;
    }
    return text;
}

void hd_fit_stallion_font(u32 *panel, const char *text, int width, int pedigree) {
    // Leave room for the overhang before the stock horizontal fit check.
    const int limit = width - 3;
    int height = panel[4];
    if (pedigree == 3) {
        height = height >= 18 ? 18 : height <= 12 ? 12 : 15;
        u32 fit = fit_font(text, height, (height * 10 + 8) / 16, height, limit);
        panel[2] = (fit >> 8) & 255;
        panel[3] = fit & 255;
        panel[4] = height;
        return;
    }
    if (pedigree == 2) {
        // News grids have two row heights. Keep the same Roman advances
        // across each grid, including the record and payout columns.
        int narrow = height == 12 ? 6 : panel[3];
        u32 fit = fit_font(text, height, narrow, height, width > 3 ? limit : 1024);
        panel[2] = (fit >> 8) & 255;
        panel[3] = fit & 255;
        return;
    }
    // The fourth generation has sixteen rows at a 6.25-pixel pitch.
    // At six pixels the vertical stems of i and l disappear at 2x.
    if (pedigree && height == 6) {
        panel[2] = panel[4] = 7;
        panel[3] = 5;
        return;
    }
    int full = pedigree ? height : panel[2];
    int narrow = pedigree ? (height * 10 + 8) / 16 : panel[3];
    const u32 fit = fit_font(text, full, narrow, height, limit);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    panel[4] = fit >> 16;
}

enum {
    OWNER_NAME_BYTES = 6, OWNER_NICKNAME_BYTES = 16,
    OWNER_NICKNAME_CELLS = 12, OWNER_NICKNAME_MODE = 10,
};

extern int hd_owner_keyboard(u8 *scratch, u32 flags, u32 clear, u32 field, u32 cells);

static u8 owner_ascii(u8 first, u8 second) {
    if (first == 0x82) {
        if (second >= 0x4f && second <= 0x58)
            return '0' + second - 0x4f;
        if (second >= 0x60 && second <= 0x79)
            return 'A' + second - 0x60;
        if (second >= 0x81 && second <= 0x9a)
            return 'a' + second - 0x81;
    }
    if (first == 0x81) {
        switch (second) {
        case 0x40: return ' ';
        case 0x43: return ',';
        case 0x44: return '.';
        case 0x46: return ':';
        case 0x48: return '?';
        case 0x49: return '!';
        case 0x5e: return '/';
        case 0x66: return 0x27;
        case 0x68: return '"';
        case 0x69: return '(';
        case 0x6a: return ')';
        case 0x7c: return '-';
        case 0x81: return '=';
        }
    }
    return 0;
}

// Consume the original Shift-JIS cell even when its display glyph is Latin.
// The game's measure and draw loops both advance by the source byte count.
// Leave standalone ideographic padding, kana, kanji and icon codes intact.
static u8 display_ascii(const u8 *p) {
    if (*p != 0x81 && *p != 0x82) return 0;
    u8 c = owner_ascii(p[0], p[1]);
    if (c == ' ' && (p[2] != 0x82 || !owner_ascii(p[2], p[3]))) return 0;
    if (c || *p != 0x81) return c;
    switch (p[1]) {
    case 0x47: return ';';
    case 0x65: return 0x27;
    case 0x67: return '"';
    case 0x7b: return '+';
    case 0x93: return '%';
    case 0x94: return '#';
    case 0x95: return '&';
    case 0x96: return '*';
    case 0x97: return '@';
    }
    return 0;
}

unsigned hd_display_glyph(const u8 *p) {
    if (*p && *p < 0x80) return *p;
    u8 c = display_ascii(p);
    if (c) return c;
    unsigned (*const decode)(const u8 *) = (void *)(0x08803f40 + 0x4244a4);
    return decode(p);
}

// Several secondary captions decode cells locally before measuring them.
int hd_caption_advance(unsigned glyph, int full, int narrow) {
    int (*const advance)(unsigned, int, int) = (void *)(0x08803f40 + 0x424538);
    if (glyph > 255 && glyph != 0x8140) {
        const u8 pair[] = {glyph >> 8, glyph, 0};
        u8 c = display_ascii(pair);
        if (c) glyph = c;
    }
    return advance(glyph, full, narrow);
}

// Compact local copies only. Never modify the keyboard or shared message cache.
static void display_cells(u8 *text) {
    const u8 *p = text;
    while (*p) {
        unsigned step = paper_unit(p);
        u8 c = step == 2 ? display_ascii(p) : 0;
        if (c) {
            *text++ = c;
        } else {
            *text++ = *p;
            if (step == 2) *text++ = p[1];
        }
        p += step;
    }
    *text = 0;
}

// The native reading encoder accepts ASCII letters but drops fullwidth
// Latin input. Normalize the six-cell base name without the Ranch/Farm suffix.
void hd_auto_farm_reading(u32 id) {
    const u8 *(*const farm_base)(u32) = (void *)(0x08803f40 + 0x4c084);
    void (*const encode)(u32, const u8 *) = (void *)(0x08803f40 + 0x4c328);
    const u8 *base = farm_base(id);
    u8 key[13];
    unsigned n = 0;
    for (; n < 12 && base[n]; ++n) key[n] = base[n];
    key[n] = 0;
    display_cells(key);
    encode(id, key);
}

void hd_dialogue_format(u8 *out, const char *format, void *args) {
    void (*const expand)(u8 *, const char *, void *) = (void *)(0x08803f40 + 0x3f98c8);
    expand(out, format, args);
    display_cells(out);
}

// Horse records have a smaller character set than the general owner IME.
// Use the same key map for navigation, insertion, and the visible keycaps.
const u8 *hd_editor_key(const u8 *editor, unsigned col, unsigned row) {
    const u8 *(*const stock)(const u8 *, unsigned, unsigned) = (void *)(0x08804000 + 0x1710c);
    const u8 *key = stock(editor, col, row);
    unsigned mode = *(const u32 *)(editor + 0x1b0);
    if ((mode == 7 || mode == 5) && *(const u32 *)(editor + 0x1a8) == 1 && key && *key) {
        if (row < 6 || col < 5 && row < 8) return key;
        if (row == 6 && col == 5) return (const u8 *)"\x81\x7c";
        if (row == 6 && col == 6) return (const u8 *)"\x81\x66";
        if (row == 6 && col == 7) return (const u8 *)"\x81\x44";
        if (row == 7 && col == 5) return (const u8 *)"\x81\x40";
        return (const u8 *)"";
    }
    return key;
}

// Both Versus panels and the editor keep their original two-byte cells.
// Only the string passed to the font renderer changes.
static char versus_key(const u8 *pair) {
    static const u8 kana[] = {
#include "hd_versus.h"
    };
    if (pair[0] == 0x82 && pair[1] >= 0x4f && pair[1] <= 0x58)
        return '0' + pair[1] - 0x4f;
    if (pair[0] == 0x83 && (unsigned)(pair[1] - 0x40) < sizeof(kana))
        return kana[pair[1] - 0x40];
    return 0;
}

// The original atlas misses these ASCII slots and replaces the character
// itself with '@'. Request the same fallback metadata while keeping the
// actual code point for the HD glyph hook. Other pages are untouched.
int hd_versus_symbol_slot(unsigned glyph, unsigned page) {
    int (*const lookup)(unsigned, unsigned) = (void *)(0x08804000 + 0x424870);
    if (!page && (glyph == '#' || glyph == '$' || glyph == '[' || glyph == ']' ||
                  glyph == '<' || glyph == '>'))
        glyph = '@';
    return lookup(glyph, page);
}

const char *hd_versus_horse(const u8 *record) {
    const char *(*const origin)(unsigned) = (void *)(0x08804000 + 0xa2ffc);
    const char *badge = origin(record[0x2c]);
    const char *name = horse_cells(translated_horse_name((const char *)record + 4));
    static char display[48];
    unsigned used = 0;
    while (*badge && used < 8) display[used++] = *badge++;
    while (*name && used < sizeof(display) - 1) display[used++] = *name++;
    display[used] = 0;
    return display;
}

static int versus_inset(const char *letter, int narrow, int cell) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    int width = measure(letter, 14, narrow, 0);
    return width < cell ? (cell - width) * 4 / 5 : 0;
}

void hd_versus_cell(u8 *renderer, int flags, const u8 *pair) {
    void (*const draw)(u8 *, int, const char *) = (void *)(0x08804000 + 0x425564);
    char label[2] = {versus_key(pair), 0};
    if (!*label) {
        draw(renderer, flags, (const char *)pair);
        return;
    }
    renderer[32] = 14;
    renderer[33] = 9;
    renderer[34] = 14;
    // A new renderer is allocated for each box on the horse card.
    *(short *)(renderer + 0x14) += versus_inset(label, 9, 15);
    draw(renderer, flags, label);
}

void *hd_versus_preview(void *panel, int x, int y, const u8 *group) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    void *result = 0;
    // A group has six 14-pixel cells. Offset each glyph independently
    // so narrow letters and punctuation never pull the cursor off its box.
    for (int i = 0; i < 6 && group[0] && group[1]; ++i, group += 2) {
        char label[2] = {versus_key(group), 0};
        if (*label)
            result = draw(panel, x + (112*i + 2)/5 + versus_inset(label, 8, 14), y, label);
    }
    return result;
}

const char *hd_key_label(const u8 *editor, unsigned col, unsigned row) {
    static const char *const initials[] = {
        "A","I","U","E","O", "Ka","Ki","Ku","Ke","Ko", "Sa","Shi","Su","Se","So",
        "Ta","Chi","Tsu","Te","To", "Na","Ni","Nu","Ne","No", "Ha","Hi","Fu","He","Ho",
        "Ma","Mi","Mu","Me","Mo", "Ya","","Yu","","Yo", "Ra","Ri","Ru","Re","Ro", "Wa"
    };
    const u8 *key = hd_editor_key(editor, col, row);
    if (!key || !*key) return (const char *)key;
    unsigned layout = *(const u32 *)(editor + 0x1a8);
    if (layout == 4 && *(const u32 *)(editor + 0x1b0) == 11) {
        static char symbol[2];
        symbol[0] = versus_key(key);
        if (*symbol) return symbol;
    }
    if (layout == 5 && col < 5 && row * 5 + col < sizeof(initials) / sizeof(*initials))
        return initials[row * 5 + col];
    if (layout == 1 || layout == 6) {
        static char letter[2];
        letter[0] = owner_ascii(key[0], key[1]);
        if (*letter == ' ') return "Sp";
        if (*letter) return letter;
    }
    return (const char *)key;
}

void *hd_key_draw(u32 *panel, int x, int y, const char *text) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    if (!text || !*text || (u8)*text >= 128) return draw(panel, x, y, text);
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    u32 a = panel[2], b = panel[3], c = panel[4];
    u32 fit = fit_font(text, 15, 9, 15, 20);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    panel[4] = 15;
    int w = measure(text, panel[2], panel[3], 0);
    void *result = draw(panel, x + (15 - w) * 4 / 5, y, text);
    panel[2] = a; panel[3] = b; panel[4] = c;
    return result;
}

static int latin_cells(const u8 *source, char *out, unsigned capacity) {
    unsigned n = 0;
    while (*source && n < capacity) {
        if (*source < 0x80 || !source[1]) return 0;
        char letter = owner_ascii(source[0], source[1]);
        if (!letter) return 0;
        out[n++] = letter;
        source += 2;
    }
    out[n] = 0;
    return !*source && n;
}

void hd_finish_input(u8 *editor) {
    void (*const collect)(u8 *) = (void *)(0x08804000 + 0x17974);
    collect(editor);
    unsigned mode = *(u32 *)(editor + 0x1b0);
    if (mode != 7 && mode != 5) return;
    u8 *field = *(u8 **)(editor + 0x308);
    char ascii[10];
    if (field && latin_cells(field, ascii, 9)) {
        unsigned i = 0;
        do { field[i] = ascii[i]; } while (ascii[i++]);
    }
}

enum { NAME_PREVIEW_INSET = 4 };

int hd_name_cursor(const u8 *editor) {
    // The caller adds 24 units per cell. Replace that distance with the
    // same rounded advances used by the 15/9/15 preview renderer.
    int (*const advance)(unsigned, int, int) = (void *)(0x08803f40 + 0x424538);
    unsigned pos = *(const u32 *)(editor + 0x2fc);
    unsigned capacity = *(const u32 *)(editor + 0x304);
    if (pos > capacity || capacity > 32) return 212;
    int x = 212 + NAME_PREVIEW_INSET;
    unsigned i = 0;
    for (; i < capacity; ++i) {
        const u8 *cell = editor + 0x30c + 3 * i;
        if (!*cell) break;
        u8 c = owner_ascii(cell[0], cell[1]);
        if (!c) return 212;
        if (i < pos) x += advance(c, 15, 9) * 8 / 5 - 24;
    }
    // At the end of the run leave room for the last letter's overhang.
    return i && i == pos ? x + 3 : x;
}

void *hd_horse_preview(u32 *panel, int x, int y, const char *text, const u8 *editor) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    unsigned mode = *(const u32 *)(editor + 0x1b0);
    if (!text || !*text) return draw(panel, x, y, text);
    char ascii[33], latin[96], original[96];
    if (latin_cells((const u8 *)text, ascii, 32))
        return draw(panel, x + NAME_PREVIEW_INSET, y, ascii);
    if (mode != 7 && mode != 5) return draw(panel, x, y, text);
    // Preserve the name-part indices for the voice and confirmation code.
    // Only expand a pair if it still matches the cells after edits/reset.
    const u16 *pair = (const u16 *)(editor + 0x8a0);
    if (mode == 7 && pair[0] != 0xffff && (u8)text[0] >= 128) {
        void (*const expand)(const u16 *, char *, int) = (void *)(0x08804000 + 0xba1a4);
        expand(pair, original, 0);
        struct EnglishName match = {original, latin};
        if (named_record(text, &match)) {
            expand(pair, latin, 1);
            if (*latin) text = latin;
        }
    }
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    text = horse_cells(text);
    int width = *(const u32 *)(editor + 0x304) * 15;
    u32 f = fit_font(text, 15, 9, 15, width - 4);
    panel[2] = (f >> 8) & 255;
    panel[3] = f & 255;
    int w = measure(text, panel[2], panel[3], 0);
    return draw(panel, x + (width - w) * 4 / 5, y, text);
}

// Expand a saved jockey name into the keyboard's two-byte cells. Use the
// same conversion as insertion, including spaces, punctuation and digits.
static int jockey_cells(const u8 *field, u8 *scratch) {
    unsigned n = 0;
    for (unsigned i = 0; i < OWNER_NAME_BYTES && field[i]; ++i) {
        u8 c = field[i];
        if (c >= 128) {
            if (i + 1 >= OWNER_NAME_BYTES || !field[i + 1]) return 0;
            scratch[n++] = c;
            scratch[n++] = field[++i];
        } else {
            unsigned code = 0x8140;
            while (code <= 0x829a && owner_ascii(code >> 8, code & 255) != c) ++code;
            if (code > 0x829a) return 0;
            scratch[n++] = code >> 8;
            scratch[n++] = code & 255;
        }
    }
    scratch[n] = 0;
    return 1;
}

static int person_edit(u8 *field, u32 flags, u32 clear, u32 kind, int preload) {
    // The editor uses two bytes per cell. The owner record uses seven
    // bytes for each name and seventeen for the form of address.
    unsigned cells = kind == OWNER_NICKNAME_MODE ? OWNER_NICKNAME_CELLS : OWNER_NAME_BYTES;
    unsigned limit = kind == OWNER_NICKNAME_MODE ? OWNER_NICKNAME_BYTES : OWNER_NAME_BYTES;
    void (*const clear_bytes)(void *, unsigned, unsigned) = (void *)0x08bfde9c;
    u8 scratch[2 * OWNER_NICKNAME_CELLS + 1];
    clear_bytes(scratch, sizeof(scratch), 0);
    if (preload && !jockey_cells(field, scratch))
        clear_bytes(scratch, sizeof(scratch), 0);
    int accepted = hd_owner_keyboard(scratch, flags, clear, kind, cells);
    if (!accepted)
        return accepted;

    u8 packed[OWNER_NICKNAME_BYTES + 1];
    unsigned used = 0;
    for (unsigned i = 0; i < 2 * cells && scratch[i]; i += 2) {
        u8 ascii = owner_ascii(scratch[i], scratch[i + 1]);
        unsigned bytes = ascii ? 1 : 2;
        if (!scratch[i + 1] || used + bytes > limit)
            return 0;
        packed[used++] = ascii ? ascii : scratch[i];
        if (!ascii)
            packed[used++] = scratch[i + 1];
    }
    for (unsigned i = 0; i <= limit; ++i)
        field[i] = i < used ? packed[i] : 0;
    return accepted;
}

int hd_owner_edit(u8 *field, u32 flags, u32 clear, u32 kind) {
    return person_edit(field, flags, clear, kind, 0);
}

// Only the ten custom riders have the two editable seven-byte fields at
// record offsets 4 and 11. The stock roster has its own reading editor.
int hd_jockey_surname(u8 *field, u32 flags, u32 id) {
    int (*const stock)(u8 *, u32, u32) = (void *)(0x08804000 + 0x16118);
    return id >= 0x148 && id < 0x152 ? person_edit(field, flags, 0, 0, 1) : stock(field, flags, 0);
}

int hd_jockey_given(u8 *field, u32 flags, u32 id) {
    int (*const stock)(u8 *, u32, u32) = (void *)(0x08804000 + 0x16144);
    return id >= 0x148 && id < 0x152 ? person_edit(field, flags, 0, 1, 1) : stock(field, flags, 0);
}

static void jockey_sort_key(u32 id) {
    const u8 *(*const family)(u32) = (void *)(0x08804000 + 0x117f70);
    const u8 *(*const given)(u32) = (void *)(0x08804000 + 0x117fcc);
    void (*const encode)(u32, const u8 *) = (void *)(0x08804000 + 0x1180c4);
    const u8 *parts[] = {family(id), given(id)};
    u8 key[2 * OWNER_NAME_BYTES + 1];
    unsigned n = 0;
    for (unsigned p = 0; p < 2; ++p)
        for (unsigned i = 0; i < OWNER_NAME_BYTES && parts[p][i]; ++i)
            key[n++] = parts[p][i];
    key[n] = 0;
    // Use the game's alphabet encoder and the original 13-byte key field.
    encode(id, key);
}

void hd_jockey_save_family(u32 id, const u8 *field) {
    void (*const save)(u32, const u8 *) = (void *)(0x08804000 + 0x117f90);
    save(id, field);
    jockey_sort_key(id);
}

void hd_jockey_save_given(u32 id, const u8 *field) {
    void (*const save)(u32, const u8 *) = (void *)(0x08804000 + 0x117fec);
    save(id, field);
    jockey_sort_key(id);
}

const char *hd_jockey_display(const u8 *family, const u8 *given) {
    const char *(*const join)(const u8 *, const u8 *) = (void *)(0x08804000 + 0x5c324);
    // Match the game's eight rotating buffers, with room for a display-only space.
    static char names[8][2 * OWNER_NAME_BYTES + 2];
    static unsigned next;
    if (!*family || !*given || *family >= 128 || *given >= 128)
        return join(family, given);
    char *out = names[next++ & 7];
    unsigned n = 0;
    for (unsigned i = 0; i < OWNER_NAME_BYTES && given[i]; ++i) out[n++] = given[i];
    out[n++] = ' ';
    for (unsigned i = 0; i < OWNER_NAME_BYTES && family[i]; ++i) out[n++] = family[i];
    out[n] = 0;
    return out;
}

int hd_owner_try_insert(u8 *editor) {
    int (*stock_insert)(u8 *) = (void *)0x0881b6a8;
    u32 mode = *(u32 *)(editor + 0x1b0);
    u32 capacity = *(u32 *)(editor + 0x304);
    unsigned limit;
    if (mode <= 1 && capacity == OWNER_NAME_BYTES)
        limit = OWNER_NAME_BYTES;
    else if (mode == OWNER_NICKNAME_MODE && capacity == OWNER_NICKNAME_CELLS)
        limit = OWNER_NICKNAME_BYTES;
    else
        return stock_insert(editor);

    const u8 *(*selected)(u8 *, u32) = (void *)0x0881b2b0;
    const u8 *glyph = selected(editor, *(u32 *)(editor + 0x1a4));
    unsigned used = owner_ascii(glyph[0], glyph[1]) ? 1 : 2;
    for (unsigned i = 0; i < capacity; ++i) {
        const u8 *cell = editor + 0x30c + 3 * i;
        if (cell[0])
            used += owner_ascii(cell[0], cell[1]) ? 1 : 2;
    }
    if (used <= limit)
        return stock_insert(editor);

    void (*play_sound)(u32, int) = (void *)0x08c1de78;
    play_sound(5, -1);
    return 0;
}

void hd_owner_clear_reading(void) {
    // Use the same packed field and size as the stock owner initializer.
    u8 *(*owner_reading)(u32) = (void *)0x0886d6d4;
    u8 *reading = owner_reading(0x29);
    for (unsigned i = 0; i < 13; ++i)
        reading[i] = 0;
}

void hd_format_timeline_title(char *out, const char *format, const char *stock) {
    (void)stock;
    const char *(*const lookup)(u32) = (void *)0x0886d49c;
    const char *surname = lookup(0x29);
    const char *given = surname + OWNER_NAME_BYTES + 1;
    for (unsigned i = 0; i < OWNER_NAME_BYTES && surname[i]; ++i)
        *out++ = surname[i];
    if (*surname && *given)
        *out++ = ' ';
    for (unsigned i = 0; i < OWNER_NAME_BYTES && given[i]; ++i)
        *out++ = given[i];
    for (const char *suffix = format + 2; *suffix; ++suffix)
        *out++ = *suffix;
    *out = 0;
}

static char *write_balance_digits(char *output, u32 value) {
    if (value >= 100)
        *output++ = '0' + value / 100;
    if (value >= 10)
        *output++ = '0' + value / 10 % 10;
    *output++ = '0' + value % 10;
    return output;
}

void hd_roster_finish(char *out, const char *format, u32 place) {
    (void)format;
    if (place == 0 || place > 99) {
        out[0] = '-';
        out[1] = 0;
        return;
    }
    out = write_balance_digits(out, place);
    const char *ending = "th";
    if (place < 11 || place > 13) {
        if (place % 10 == 1) ending = "st";
        if (place % 10 == 2) ending = "nd";
        if (place % 10 == 3) ending = "rd";
    }
    out[0] = ending[0];
    out[1] = ending[1];
    out[2] = 0;
}

// One scratch line, like the original list callback. Allow room for
// two names, both separators and the longer of "18th" and "DNF".
static char post_row[96];

static void post_name(char *out, const char *name) {
    const u8 *p = (const u8 *)name;
    while (p && *p) {
        unsigned bytes = paper_unit(p);
        if (out + bytes > post_row + sizeof(post_row) - 11) break;
        while (bytes--) *out++ = *p++;
    }
    *out = 0;
}

char *hd_post_rider(char *unused, const char *name) {
    (void)unused;
    post_name(post_row, name);
    return post_row;
}

char *hd_post_separator(char *row) {
    while (*row) ++row;
    *row++ = ' ';
    *row++ = '/';
    *row++ = ' ';
    *row = 0;
    return row;
}

void hd_post_horse(char *out, const char *name) {
    post_name(out, name);
}

// The name editor always divides this count by two. An odd Latin name's
// last cell holds one letter and its existing terminator, both in bounds.
u32 hd_paired_name_length(const u8 *s) {
    unsigned bytes = 0, latin = 1;
    while (s[bytes]) {
        if (s[bytes] < 0x20 || s[bytes] > 0x7e)
            latin = 0;
        bytes++;
    }
    return latin && bytes < 18 ? bytes + (bytes & 1) : bytes;
}

int hd_confirm_stock_name(const u8 *editor) {
    // Confirm uses all nine cells. The preview's count omits the final
    // single letter of odd Latin names. Compare the complete copy before
    // the custom kana encoder runs, preserving the original pair of IDs.
    int (*const original)(const u8 *) = (void *)(0x08804000 + 0x195cc);
    const u8 *(*const lookup)(u32, u32) = (void *)(0x08804000 + 0x6eb1c);
    const u8 *entered = *(const u8 *const *)(editor + 0x308);
    u16 id = *(const u16 *)(editor + 0x878);
    if (!entered || !*entered || id >= 7500)
        return original(editor);
    unsigned n = 0;
    while (n < 18 && entered[n] >= 0x20 && entered[n] <= 0x7e)
        ++n;
    if (entered[n])
        return original(editor);
    const u8 *latin = lookup(id, 1);
    if (!latin)
        return 0;
    for (unsigned i = 0; i <= n; ++i)
        if (latin[i] != entered[i])
            return 0;
    return 1;
}

void *hd_weekly_person(u32 *panel, int x, int y, const char *name) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    u32 full = panel[2], narrow = panel[3];
    char label[48];
    if (name && name[0] >= 'A' && name[0] <= 'Z') {
        const char *surname = name;
        for (const char *p = name; *p; ++p)
            if (*p == ' ')
                surname = p + 1;
        if (surname != name && *surname) {
            label[0] = *name;
            label[1] = '.';
            label[2] = ' ';
            unsigned n = 3;
            while (*surname && n + 1 < sizeof(label))
                label[n++] = *surname++;
            label[n] = 0;
            if (!*surname)
                name = label;
        }
    }
    u32 fit = fit_font(name, 12, 6, 12, 65);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    void *result = draw(panel, x + 4, y, name);
    panel[2] = full;
    panel[3] = narrow;
    return result;
}

void hd_debut_race(char *out, const char *format, const char *track, unsigned number) {
    (void)format;
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    unsigned n = 0;
    if (track) {
        while (track[n] && n < 16) {
            out[n] = track[n];
            out[++n] = 0;
            if (measure(out, 12, 6, 0) > 28) {
                out[n-1] = '.';
                break;
            }
        }
    }
    out[n++] = ' ';
    *write_balance_digits(out + n, number) = 0;
}

void hd_schedule_card(char *out, const char *format, unsigned month, unsigned week,
                      const char *track, const char *surface, unsigned metres) {
    (void)format;
    static const char months[] = "JanFebMarAprMayJunJulAugSepOctNovDec";
    if (month >= 1 && month <= 12) {
        for (int i = 0; i < 3; ++i)
            *out++ = months[(month - 1) * 3 + i];
    } else {
        out = write_balance_digits(out, month);
    }
    *out++ = ' ';
    *out++ = 'W';
    *out++ = 'k';
    *out++ = ' ';
    out = write_balance_digits(out, week);
    *out++ = ' ';
    for (unsigned n = 0; track && track[n] && n < 24; ++n)
        *out++ = track[n];
    *out++ = ' ';
    for (unsigned n = 0; surface && surface[n] && n < 8; ++n)
        *out++ = surface[n];
    *out++ = ' ';
    if (metres >= 1000)
        *out++ = '0' + metres / 1000;
    *out++ = '0' + metres / 100 % 10;
    *out++ = '0' + metres / 10 % 10;
    *out++ = '0' + metres % 10;
    *out++ = 'm';
    *out = 0;
}

const char *hd_stakes_age_group(u32 group) {
    static const char *const names[] = {"2yo", "2yo+", "3yo", "3yo+", "4yo+"};
    return group < sizeof(names) / sizeof(names[0]) ? names[group] : "";
}

static const char *latin_grade(const u8 *stock) {
    static const char *const grades[] = {"G1", "G2", "G3"};
    static const char *const jpn_grades[] = {"Jpn1", "Jpn2", "Jpn3"};
    if (!stock)
        return "";
    if (stock[0] == 0x82 && stock[1] == 0x6e && stock[2] == 0x82 && stock[3] == 0x6f)
        return "OP";
    const int local = stock[0] == 0xf0 && stock[1] == 0x8a;
    if (local || (stock[0] == 0x82 && stock[1] == 0x66)) {
        const u8 *level = stock + 2;
        if (level[0] == 0x87 && level[1] >= 0x54 && level[1] <= 0x56)
            return (local ? jpn_grades : grades)[level[1] - 0x54];
    }
    return (const char *)stock;
}

const char *hd_stakes_grade(u32 race) {
    const u8 *(*const lookup)(u32) = (void *)0x0887aaec;
    return latin_grade(lookup(race));
}

const char *hd_pending_grade(u32 race, u32 mode) {
    const u8 *(*const lookup)(u32, u32) = (void *)(0x08804000 + 0x76b4c);
    return latin_grade(lookup(race, mode));
}

void hd_format_stakes_percent(char *out, const char *format, u32 value) {
    (void)format;
    out = write_balance_digits(out, value);
    // The stock text renderer maps raw ASCII percent to its control glyph.
    *out++ = (char)0x81;
    *out++ = (char)0x93;
    *out = 0;
}

void hd_format_stakes_distance(char *out, const char *format, const char *surface, u32 meters) {
    (void)format;
    *out++ = surface[0] == 'D' ? 'D' : 'T';
    *out++ = ' ';
    if (meters >= 1000) {
        *out++ = '0' + meters / 1000;
        *out++ = '0' + meters / 100 % 10;
        *out++ = '0' + meters / 10 % 10;
        *out++ = '0' + meters % 10;
    } else {
        out = write_balance_digits(out, meters);
    }
    *out = 0;
}

void *hd_meet_date(void *panel, int x, int y, const char *date) {
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    // Replace the byte-count centring with the actual Roman advance.
    (void)x;
    return draw(panel, 320 - measure(date, 10, 6, 0) * 4 / 5, y, date);
}

void hd_meet_caption(void *renderer, const char *name, u32 flags) {
    void (*const set_font)(void *, int, int, int) = (void *)0x08c29cac;
    void (*const draw)(void *, const char *, u32) = (void *)0x08c2a5a8;
    u32 fit = fit_font(name, 10, 6, 10, 70);
    set_font(renderer, (fit >> 8) & 255, fit & 255, 10);
    draw(renderer, name, flags);
}

const char *hd_meet_weights(u32 race) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x76d54);
    const char *label = lookup(race);
    static const struct EnglishName weights[] = {
        {"Age-Based Weights", "WFA"}, {"Special Weight", "Set Wt"},
        {"Handicap", "Hcp"}, {"Set Weights", "Set Wt"}
    };
    for (u32 i = 0; label && i < sizeof(weights) / sizeof(weights[0]); ++i)
        if (named_record(label, weights + i)) return weights[i].english;
    return label;
}

const char *hd_rotation_surface(u32 race) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x75dd8);
    const char *label = lookup(race);
    return label && *label == 'D' ? "D" : "T";
}

const char *hd_rotation_name(u32 region, u32 index) {
    const char *(*const lookup)(u32, u32) = (void *)(0x08804000 + 0xb3fd0);
    const char *name = lookup(region, index);
    static const struct EnglishName legacy[60] = {
#include "hd_rotation.h"
    };
    if (!name || region >= 3 || index >= 20) return name;
    u32 id = region * 20 + index;
    if ((u8)name[0] == 0x82 && (u8)name[1] == 0x76 &&
        (u8)name[2] == 0x82 && (u8)name[3] == 0x71 &&
        (u8)name[4] == 0x82 && (u8)name[5] == 0x62 && !name[6]) return "WRC";
    // Old translations could fill all 19 bytes without a terminator.
    // A renamed row may also have moved, so never read beyond this slot.
    unsigned match = legacy[id].source != 0;
    for (unsigned i = 0; i < 19; ++i) {
        if (!name[i]) return name;
        if (match && name[i] != legacy[id].source[i]) match = 0;
    }
    if (match) return legacy[id].english;
    static char bounded[60][20];
    for (unsigned i = 0; i < 19; ++i) bounded[id][i] = name[i];
    bounded[id][19] = 0;
    return bounded[id];
}

void hd_format_balance(char *output, const char *stock_format, u32 units) {
    (void)stock_format;
    // The balance is stored in 10,000 yen units. Fit the header's
    // twelve-character alignment field even at the game's maximum balance.
    if (units == 0) {
        *output++ = '0';
    } else if (units < 100) {
        output = write_balance_digits(output, units * 10);
        *output++ = ',';
        *output++ = '0';
        *output++ = '0';
        *output++ = '0';
    } else {
        u32 scale = 100;
        char suffix = 'M';
        if (units >= 100000000) {
            scale = 100000000;
            suffix = 'T';
        } else if (units >= 100000) {
            scale = 100000;
            suffix = 'B';
        }
        output = write_balance_digits(output, units / scale);
        u32 decimal = (units % scale) / (scale / 100);
        if (decimal != 0) {
            *output++ = '.';
            *output++ = '0' + decimal / 10;
            if (decimal % 10 != 0)
                *output++ = '0' + decimal % 10;
        }
        *output++ = suffix;
    }
    for (unsigned i = 0; i < sizeof(" yen"); ++i)
        output[i] = " yen"[i];
}

void hd_format_stud_fee(char *output, const char *stock_format, u32 units) {
    if (units >= 100 || units == 0) {
        hd_format_balance(output, stock_format, units);
        return;
    }
    output = write_balance_digits(output, units * 10);
    for (unsigned i = 0; i < sizeof("k yen"); ++i)
        output[i] = "k yen"[i];
}

void hd_format_payout(char *out, const char *format, u32 tens) {
    (void)format;
    // Append the last zero as a digit so even the largest payout can
    // be grouped without overflowing a 32-bit multiplication.
    char digits[11] = {'0'};
    unsigned n = 1;
    while (tens) {
        digits[n++] = '0' + tens % 10;
        tens /= 10;
    }
    while (n) {
        *out++ = digits[--n];
        if (n && n % 3 == 0) *out++ = ',';
    }
    for (unsigned i = 0; i < sizeof(" yen"); ++i) *out++ = " yen"[i];
}

void *hd_draw_payout(u32 *panel, int x, int y, const char *text) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    u32 full = panel[2], narrow = panel[3];
    u32 fit = fit_font(text, 16, 10, 16, 70);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    int width = measure(text, panel[2], panel[3], 0);
    void *node = draw(panel, x + 116 - (width * 8 + 4) / 5, y, text);
    panel[2] = full;
    panel[3] = narrow;
    return node;
}

void *hd_draw_money(void *panel, int x, int y, int units) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    char text[24];
    if (units < 0)
        text[0] = '-';
    hd_format_stud_fee(text + (units < 0), 0, units < 0 ? 0u - (u32)units : (u32)units);
    return draw(panel, x, y, text);
}

void *hd_draw_bet_count(void *panel, int x, int y, u32 count) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    char text[12];
    *write_balance_digits(text, count) = 0;
    return draw(panel, x, y, text);
}

void *hd_draw_ticket_count(void *panel, int x, int y, u32 count) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    char text[20];
    char *end = write_balance_digits(text, count);
    const char *unit = count == 1 ? " bet" : " bets";
    do *end++ = *unit; while (*unit++);
    return draw(panel, x, y, text);
}

const char *hd_editor_style(u32 type) {
    static const char *const labels[] = {
        "Runaway", "Lead", "Stalk", "Close", "Deep Cl.",
        "Vers. Fwd", "Vers. Late", "Versatile"
    };
    const char *(*const lookup)(u32) = (void *)(0x08803f40 + 0xa2f30);
    return type < 8 ? labels[type] : lookup(type);
}

void hd_jockey_prompt(char *out, const char *format, const char *field) {
    void (*const render)(char *, const char *, const char *) = (void *)0x08bfd830;
    if ((u32)field == 0x08803f40 + 0x4678d8) field = "a surname";
    if ((u32)field == 0x08803f40 + 0x4678dc) field = "a given name";
    render(out, format, field);
}

const char *hd_editor_grade(u32 grade) {
    static const char *const letters[] = {"C", "B", "A", "S"};
    const char *(*const lookup)(u32) = (void *)(0x08803f40 + 0xa2410);
    return grade < 4 ? letters[grade] : lookup(grade);
}

static void *race_cell(u32 *panel, int x, int y, const char *name, int height, int limit) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    u32 full = panel[2], narrow = panel[3], old_height = panel[4];
    u32 fit = fit_font(name, height, (height * 10 + 8) / 16, height, limit);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    panel[4] = height;
    void *node = draw(panel, x, y, name);
    panel[2] = full;
    panel[3] = narrow;
    panel[4] = old_height;
    return node;
}

void *hd_before_stable(u32 *panel, int x, int y, const char *unused) {
    (void)unused;
    const char *label = "Not yet stabled";
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    // The original three 16-pixel glyphs start at x. Convert the shift
    // between the two midpoints to the panel's 8/5 coordinate scale.
    int delta = measure(label, 16, 10, 0) - 48;
    return race_cell(panel, x - (delta * 4 + 2) / 5, y, label, 16, 200);
}

void *hd_paddock_name(u32 *panel, int x, int y, u32 horse) {
    return race_cell(panel, x, y, hd_farm_runner(horse), 16, 145);
}

const char *hd_list_distance(u32 type) {
    const char *(*const stock)(u32) = (void *)(0x08804000 + 0xa2570 - 0xc0);
    static const char *const labels[] = {
        "Sprint", "Mile", "Middle", "Classic", "Long",
        "Vers. (Short)", "Vers. (Mid)", "Vers. (Long)"
    };
    return type < 8 ? labels[type] : stock(type);
}

const char *hd_pairing_growth(u32 growth) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0xa238c - 0xc0);
    // The stock comparison uses the same caption for both late-maturing
    // variants. Keep them distinct from the ordinary "Late" category.
    const char *text = lookup(growth);
    const struct EnglishName late = {"Late Maturing", "Very Late"};
    const char *shorter = text ? named_record(text, &late) : 0;
    return shorter ? shorter : text;
}

extern const struct EnglishName hd_clubs[];

// Resolve only complete generated display strings. Do not change IDs,
// abbreviated data stored in saves, or the player's editable fields.
const char *hd_list_label(const char *text) {
    static char result[48];
    if (!text || !*text)
        return text;
    if ((u8)*text >= 0x80) {
        const char *name;
        for (const struct EnglishName *p = hd_clubs; p->source; ++p)
            if ((name = named_record(text, p))) return name;
        for (unsigned i = 0; i < 60; ++i)
            if ((name = named_record(text, hd_sire_lines + i))) return name;
        for (unsigned i = 0; i < 25; ++i)
            if ((name = named_record(text, hd_farm_names + i))) return name;
        for (unsigned i = 0; i < 224; ++i)
            if ((name = named_record(text, hd_breeder_names + i))) return name;
        const struct EnglishName open = {"\x82\x6e\x82\x6f", "OP"};
        if (named_record(text, &open)) return "OP";
        return text;
    }
    const u8 *s = (const u8 *)text;
    unsigned n = 0, separators = 0, units = 0, part = 0;
    while (*s == ' ') ++s;
    if (*s < '0' || *s > '9') return text;
    while (*s && n < sizeof(result) - 1) {
        if (*s >= '0' && *s <= '9') {
            part = part * 10 + (*s - '0');
            result[n++] = *s++;
        } else if (*s == ' ') {
            ++s;
        } else if (*s == '-') {
            ++separators;
            result[n++] = *s++;
        } else if (s[0] == 0x89 && s[1] == 0xad) {
            units = part * 10000;
            part = 0;
            s += 2;
        } else if (s[0] == 0x96 && s[1] == 0x9c) {
            units += part;
            part = 0;
            s += 2;
        } else if (s[0] == 0x89 && s[1] == 0x7e && !s[2] && !part && !separators) {
            hd_format_stud_fee(result, 0, units);
            return result;
        } else return text;
    }
    result[n] = 0;
    return !*s && separators == 3 && !units ? result : text;
}

void *hd_manager_name(u32 *panel, int x, int y, const char *name) {
    // From x=314 to the fee at 446 there are 82.5 native pixels.
    return race_cell(panel, x, y, name, 14, 79);
}

const char *hd_horse_owner(u32 owner) {
    const char *(*const lookup)(u32) = (void *)(0x08804000 + 0x6bda8);
    return hd_list_label(lookup(owner));
}

const char *hd_roster_label(const char *text, u32 column, u32 width_callback) {
    // Only the stallion picker's Status cell. Preserve the full wording
    // in descriptions and leave player-entered names alone.
    if (width_callback == 0x088fc4f8 && column == 16 && text) {
        const struct EnglishName status = {"Private Ownership", "Private"};
        if (named_record(text, &status)) return status.english;
    }
    return hd_list_label(text);
}

void hd_report_amount(char *out, const char *format, int units) {
    if (units < 0)
        *out++ = '-';
    hd_format_stud_fee(out, format, units < 0 ? 0u - (u32)units : (u32)units);
    while (*out && *out != ' ') ++out;
    *out = 0;
}

void hd_report_title(char *out, const char *format, unsigned month) {
    (void)format;
    const char *months = "JanFebMarAprMayJunJulAugSepOctNovDec";
    unsigned start = month >= 1 && month <= 12 ? 3 * (month - 1) : 0;
    for (unsigned i = 0; i < 3; ++i) *out++ = months[start + i];
    for (unsigned i = 0; i < sizeof(" Report (yen)"); ++i) *out++ = " Report (yen)"[i];
}

void hd_finance_axis(char *output, const char *format, u32 hundreds) {
    if (*format == '-') *output++ = '-';
    hd_format_balance(output, format, hundreds * 10000);
}

void hd_format_script_amount(char *output, const char *format, u32 amount) {
    if (format[0] == '%' && format[1] == 'k' && format[2] == '\0') {
        hd_format_stud_fee(output, format, amount);
        return;
    }
    void (*const stock_format)(char *, const char *, u32) = (void *)0x08bfd830;
    stock_format(output, format, amount);
}

void hd_format_stallion_record(char *output, const char *stock_format, u32 starts, u32 wins) {
    (void)stock_format;
    const char *labels[] = {" start", " win"};
    const u32 amounts[] = {starts, wins};
    for (int field = 0; field < 2; ++field) {
        output = write_balance_digits(output, amounts[field]);
        for (const char *label = labels[field]; *label; ++label)
            *output++ = *label;
        if (amounts[field] != 1)
            *output++ = 's';
        if (field == 0) {
            *output++ = ',';
            *output++ = ' ';
        }
    }
    *output = '\0';
}

const char *hd_racehorse_age(const char *sex, u32 age) {
    static char age_and_sex[48];
    const char *kind = sex;
    if (sex[0] == 'M' && sex[1] == '\0')
        kind = age < 4 ? "Colt" : "Horse";
    else if (sex[0] == 'F' && sex[1] == '\0')
        kind = age < 4 ? "Filly" : "Mare";
    else if (sex[0] == 'G' && sex[1] == '\0')
        kind = "Gelding";
    char *output = write_balance_digits(age_and_sex, age);
    *output++ = 'y';
    *output++ = 'o';
    *output++ = ' ';
    while (*kind && output < age_and_sex + sizeof(age_and_sex) - 1)
        *output++ = *kind++;
    *output = '\0';
    return age_and_sex;
}

extern const u16 hd_dialogue_advances[95];
extern const signed char hd_dialogue_kerning[95][95];
extern const u8 hd_dialogue_tiles[94][8][512];
extern const u8 hd_paper_icons[3][512];

// Race presentations use a separate copy of each name, 92 bytes apart.
// Match only pointers to those fields and consult the current entry IDs.
static const char *race_name(const char *text) {
    const u16 *ids = (const u16 *)0x08d65604;
    unsigned offset = (u32)text - 0x08d65714;
    if (offset < 18 * 92 && offset % 92 == 0) {
        const char *name = hd_farm_runner(ids[offset / 92]);
        if (name && *name) return name;
    }
    return translated_horse_name(text);
}

void hd_race_camera(const char *name, int mode) {
    void (*const camera)(const char *, int) = (void *)(0x08803f40 + 0x310734);
    camera(race_name(name), mode);
}

void hd_starting_field(u8 *renderer, const char *source, int flags) {
    const char *name = race_name(source);
    draw_fitted_cell(renderer, name, flags, fit_font(name, 13, 8, 13, 117));
}

void hd_race_meeting(char *out, const char *fmt, int meet, const char *track) {
    void (*const format)(char *, const char *, int, const char *) = (void *)0x08bfd830;
    static const char *const venues[] = {
        "Kyoto", "Kokura", "Sapporo", "Chukyo", "Tokyo",
        "Nakayama", "Niigata", "Hakodate", "Hanshin", "Fukushima"
    };
    unsigned offset = (u32)track - (0x08803f40 + 0x472118);
    if (offset < 80 && !(offset & 7))
        format(out, "M%d %s", meet, venues[offset / 8]);
    else
        format(out, fmt, meet, track);
}

void *hd_parade_runner(u32 *panel, int x, int y, u32 id) {
    return race_cell(panel, x, y, hd_farm_runner(id), 15, 96);
}

void hd_results_name(int color, u8 *renderer, int width, const char *source) {
    void (*const set_color)(void *, int) = (void *)(0x08803f40 + 0x425ad8);
    const char *name = race_name(source);
    set_color(renderer, color & 65535);
    draw_fitted_cell(renderer, name, 0, fit_font(name, 15, 9, 15, width - 4));
}

void hd_comment_name(char *out, const char *source) {
    const char *name = race_name(source);
    // The name is followed by the game's color reset and more commentary.
    // The longest expanded row is below 302 bytes with 30-byte names.
    unsigned n = 0;
    while (name && name[n] && n < 30) {
        out[n] = name[n];
        ++n;
    }
    out[n] = 0;
    display_cells((u8 *)out);
}

// Keep the pen in 1/1024 layout units. Each glyph has eight subpixel
// variants. Round the quad origin down to the PSP pixel grid and put
// the remaining fraction in the texture, as on the dialogue screen.
static void race_glyph(u8 *leaf, u8 c, int x1024, unsigned size, int height) {
    if (!leaf || c < '!' || c > '~' || *(u16 *)(leaf + 0x44) != c) return;
    int eighths = (x1024 * 5 + 512) / 1024 - (int)size;
    int pixel = eighths >> 3;
    unsigned phase = ((eighths & 7) * 16 + size / 2) / size;
    if (phase > 7) {
        if ((8 - (eighths & 7)) * 32 < (int)(128 - 7 * size)) {
            ++pixel;
            phase = 0;
        } else phase = 7;
    }
    *(short *)(leaf + 0x1c) = (8 * pixel + (pixel > 0 ? 4 : 0)) / 5;
    *(u16 *)(leaf + 0x20) = size;
    *(u16 *)(leaf + 0x22) = height;
    *(const u8 **)(leaf + 0x4c) = hd_dialogue_tiles[c - '!'][phase];
}

static int race_advance(u8 c, u8 next) {
    if (c < 32 || c > 126) return 1024;
    int kern = next >= 32 && next <= 126 ? 4 * hd_dialogue_kerning[c - 32][next - 32] : 0;
    return hd_dialogue_advances[c - 32] + kern;
}

// The Finish screen mixes formatted text and direct draws. Measure the
// finished glyph run so both paths use the same spacing and keep their colors.
static void finish_spacing(u8 *renderer, int size, int pixels) {
    u8 *first = renderer ? *(u8 **)renderer : 0;
    if (!first) return;
    int width = 0;
    for (u8 *leaf = first; leaf; leaf = *(u8 **)(leaf + 0x40)) {
        unsigned c = *(u16 *)(leaf + 0x44);
        if (c < 32 || c > 126) return;
        u8 *next = *(u8 **)(leaf + 0x40);
        width += race_advance(c, next ? next[0x44] : 0);
    }
    // Five screen pixels per eight layout units. Only narrow a run if
    // its measured width actually exceeds the column.
    int fit = size;
    while (fit > 4 && width * fit * 5 > pixels * 8192) --fit;
    int pen = *(short *)(first + 0x1c) * 1024;
    for (u8 *leaf = first; leaf; leaf = *(u8 **)(leaf + 0x40)) {
        u8 *next = *(u8 **)(leaf + 0x40);
        race_glyph(leaf, leaf[0x44], pen, fit, size);
        pen += fit * race_advance(leaf[0x44], next ? next[0x44] : 0);
    }
}

u8 *hd_finish_info_spacing(u8 *renderer, int x) {
    // Stable/owner, sex and age, weight.
    finish_spacing(renderer, 15, x == 112 ? 124 : x == 328 ? 27 : 22);
    return renderer;
}

static void finish_text(u8 *renderer, const char *text, int flags, int size, int pixels) {
    draw_fitted_cell(renderer, text, flags, fit_font(text, size, 9, size, pixels));
    finish_spacing(renderer, size, pixels);
}

void hd_finish_cell(int color, u8 *renderer, int width, const char *source) {
    void (*const set_color)(void *, int) = (void *)(0x08803f40 + 0x425ad8);
    set_color(renderer, color & 65535);
    if (width == 48) {
        // Keep the long status descriptions elsewhere in the game.
        const struct EnglishName dist = {"Distanced", "Dist."};
        const struct EnglishName dnf = {"Did Not Finish", "DNF"};
        if (source && named_record(source, &dist)) source = dist.english;
        if (source && named_record(source, &dnf)) source = dnf.english;
        finish_text(renderer, source, 0, 14, 45);
    } else if (width == 45) {
        finish_text(renderer, race_name(source), 0, 14, 45);
    } else {
        finish_text(renderer, race_name(source), 0, 15, width - 6);
    }
}

void hd_finish_winner(u8 *renderer, int flags, const char *source) {
    finish_text(renderer, race_name(source), flags, 16, 270);
}

void hd_finish_rider(u8 *renderer, int flags, const char *name) {
    finish_text(renderer, name, flags, 14, 45);
}

// The original 32-byte local buffer also held the color escape and
// suffix. Fit the full caption by its visible width between the L/R icons.
void hd_camera_caption(u8 *panel, const char *name, int colored) {
    u8 *renderer = *(u8 **)(panel + 0x18);
    void (*const clear)(void *) = (void *)(0x08803f40 + 0x425cec);
    void (*const color)(void *, int) = (void *)(0x08803f40 + 0x425ad8);
    void (*const font)(void *, int, int, int) = (void *)(0x08803f40 + 0x425d6c);
    void (*const draw)(void *, const char *, int) = (void *)(0x08803f40 + 0x426668);
    void (*const place)(void *, int, int) = (void *)(0x08803f40 + 0x425910);
    char label[48];
    unsigned n = 0;
    while (name && name[n] && n < sizeof(label) - 8) {
        label[n] = name[n];
        ++n;
    }
    if (colored) {
        label[n++] = 27;
        label[n++] = 'C';
        label[n++] = '0';
    }
    for (const char *p = " Cam"; *p; ++p) label[n++] = *p;
    label[n] = 0;
    display_cells((u8 *)label);
    n = 0;
    while (label[n]) ++n;
    int width = 0;
    for (unsigned i = 0; i < n; ++i) {
        if (label[i] == 27) { i += 2; continue; }
        width += race_advance(label[i], label[i + 1]);
    }
    int size = 12;
    while (size > 4 && size * width > 150 * 1024) --size;
    clear(renderer);
    color(renderer, colored ? 16 : 0);
    font(renderer, 12, 8, 12);
    draw(renderer, label, 0);
    place(renderer, 504 - (width * size + 1024) / 2048, 412);
    u8 *leaf = *(u8 **)renderer;
    if (!leaf) return;
    int pen = *(short *)(leaf + 0x1c) * 1024;
    for (unsigned i = 0; i < n && leaf; ++i) {
        if (label[i] == 27) { i += 2; continue; }
        race_glyph(leaf, label[i], pen, size, 13);
        pen += size * race_advance(label[i], label[i + 1]);
        leaf = *(u8 **)(leaf + 0x40);
    }
}

static unsigned comment_fraction;

static unsigned comment_width(const u8 *p) {
    return *p < 32 || *p > 126 ? 21 * 1024 : 13 * race_advance(*p, p[1]);
}

// The stock ticker has three rows of 48 glyph objects. Preserve the
// control bytes, scrolling and reveal timing. v0 remains the Shift-JIS
// lead-byte test. v1 requests a line break before the current character.
unsigned long long hd_comment_wrap(const u8 *state) {
    int (*const is_lead)(int) = (void *)(0x08803f40 + 0x3fa278);
    unsigned idx = *(const u32 *)(state + 0x3b8) - 1;
    const u8 *p = state + 0x3d2 + idx;
    unsigned count = *(const u32 *)(state + 0x36c);
    unsigned pen = *(const u32 *)(state + 0x374);
    unsigned limit = *(const u32 *)(state + 0x3c4) ? 400 : 566;
    unsigned width = comment_width(p), cells = 1;
    if (*p > 32 && *p <= 126 && idx && (p[-1] == ' ' || p[-1] == 0xa3)) {
        while (cells < 48 && p[cells] > 32 && p[cells] <= 126) {
            width += comment_width(p + cells);
            ++cells;
        }
    }
    unsigned wrap = count && (count + cells > 48 ||
                              pen * 1024 + comment_fraction + width > limit * 1024);
    return ((unsigned long long)wrap << 32) | (unsigned)is_lead(*p);
}

void hd_comment_letter(void *renderer, u8 *state, const u8 *letter) {
    void (*const draw)(void *, const u8 *, int) = (void *)(0x08803f40 + 0x426668);
    draw(renderer, letter, 0);
    u8 *leaf = *(u8 **)renderer;
    if (!*(u32 *)(state + 0x36c) || !*(u32 *)(state + 0x374)) comment_fraction = 0;
    if (leaf) race_glyph(leaf, *letter, *(short *)(leaf + 0x1c) * 1024 + comment_fraction, 13, 13);
    unsigned idx = *(u32 *)(state + 0x3b8);
    unsigned delta = comment_fraction + (*letter >= 32 && *letter <= 126 ?
                     13 * race_advance(*letter, state[0x3d2 + idx]) : 21 * 1024);
    *(u32 *)(state + 0x374) += delta / 1024;
    comment_fraction = delta % 1024;
}

// The paper uses 60 layout units per runner (37.5 PSP pixels). Move the
// existing glyphs within their original panel so the game's scrolling,
// clipping, colors, pedigree symbols and ownership of the nodes still apply.
enum { PAPER_FIELD = 18, PAPER_NAME = 40, PAPER_SLOTS = 3 * PAPER_NAME + 48 };
extern void hd_paper_rule(u32 *panel, int x, int y, int width);
static struct PaperHorse {
    int x, fact_y;
    char dam[PAPER_NAME], sire[PAPER_NAME], name[PAPER_NAME];
} paper_horses[PAPER_FIELD];
static int paper_count, paper_active, paper_facts;
static unsigned paper_fact_no;
static u8 *paper_pointer, *paper_fact_pointer, *paper_slots[PAPER_SLOTS];

static void *paper_draw(u32 *panel, int x, int y, const char *name) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    u32 wrap = panel[11], lines = panel[12];
    panel[11] = panel[12] = 0;
    void *node = draw(panel, x, y, name ? name : "");
    panel[11] = wrap;
    panel[12] = lines;
    return node;
}

static void paper_quad(u8 *leaf, int x, int y, int w, int h, const u8 *tile) {
    *(short *)(leaf + 0x1c) = x;
    *(short *)(leaf + 0x1e) = y;
    *(u16 *)(leaf + 0x20) = w;
    *(u16 *)(leaf + 0x22) = h;
    if (tile) *(const u8 **)(leaf + 0x4c) = tile;
}

// One stack-allocated line plan per label. Prefer whole words. Split
// unusually long single words only once they exceed a full line at 8.
struct PaperRow { unsigned first, end, width; };
static unsigned paper_advance(u8 c) {
    return c >= 32 && c < 127 ? hd_dialogue_advances[c - 32] : 1024;
}

static int paper_rows(const u8 *s, struct PaperRow *rows, int limit, int width, int size) {
    unsigned p = 0, n = 0, room = width * 1024 / size;
    while (s[p]) {
        while (s[p] == ' ') ++p;
        if (!s[p]) break;
        if (n == (unsigned)limit) return 0;
        unsigned first = p, used = 0, space = first, before = 0;
        while (s[p]) {
            if (s[p] == ' ') {
                space = p;
                before = used;
            }
            unsigned next = used + paper_advance(s[p]);
            if (next > room) {
                if (space > first) {
                    p = space;
                    used = before;
                } else if (size > 8) return 0;
                break;
            }
            used = next;
            p += paper_unit(s + p);
        }
        rows[n].first = first;
        rows[n].end = p;
        rows[n++].width = used;
    }
    // For two lines, try every whole-word break. Avoid leaving a short
    // final word alone when both halves can use the same font size.
    if (n == 2 && rows[1].first > rows[0].end) {
        unsigned start = rows[0].first, end = rows[1].end;
        unsigned best = rows[0].width > rows[1].width ? rows[0].width : rows[1].width;
        unsigned left = 0;
        for (unsigned i = start; i < end; i += paper_unit(s + i)) {
            if (s[i] == ' ' && i > start && s[i-1] != ' ') {
                unsigned j = i + 1, right = 0;
                while (j < end && s[j] == ' ') ++j;
                for (unsigned k = j; k < end; k += paper_unit(s + k))
                    right += paper_advance(s[k]);
                if (left < best && right < best && right) {
                    rows[0].end = i;
                    rows[0].width = left;
                    rows[1].first = j;
                    rows[1].width = right;
                    best = left > right ? left : right;
                }
            }
            left += paper_advance(s[i]);
        }
    }
    return n;
}

static void *paper_label(u32 *panel, int x, int y, const char *name,
                         int width, int height, int size, int max_rows) {
    char local[PAPER_NAME];
    unsigned n = 0;
    while (name && n < sizeof(local) && name[n]) ++n;
    if (name && n < sizeof(local)) {
        for (unsigned i = 0; i <= n; ++i) local[i] = name[i];
        display_cells((u8 *)local);
        name = local;
    }
    const u8 *s = (const u8 *)(name ? name : "");
    struct PaperRow rows[6];
    int fit = size, count;
    while (!(count = paper_rows(s, rows, max_rows, width - 4, fit)) && fit > 5) --fit;
    // A very long generated name can use extra lines in the same band.
    if (!count) count = paper_rows(s, rows, 6, width - 4, fit);
    void *node = paper_draw(panel, x, y, name);
    u8 *leaf = node ? *(u8 **)node : 0;
    if (!leaf || !count) return node;
    int line = size + 3;
    if (line * count > height) line = height / count;
    int top = y + (height - count * line) / 2;
    int ink = line < size + 1 ? line : size + 1;
    if (ink > fit + 4) ink = fit + 4;
    top += (line - ink) / 2;
    unsigned at = 0;
    for (int i = 0; i < count; ++i) {
        unsigned pen = 0;
        int left = x * 1024 + (width * 1024 - (int)rows[i].width * fit) / 2;
        while (at < rows[i].end && leaf) {
            u8 c = s[at];
            if (at >= rows[i].first) {
                int px = left + pen * fit;
                paper_quad(leaf, px / 1024, top, fit, ink, 0);
                race_glyph(leaf, c, px, fit, ink);
                pen += paper_advance(c);
            }
            at += paper_unit(s + at);
            leaf = *(u8 **)(leaf + 0x40);
        }
        top += line;
    }
    return node;
}

static void paper_remember(char *out, const char *s) {
    unsigned i = 0;
    while (s && s[i] && i < PAPER_NAME - 1) {
        out[i] = s[i];
        ++i;
    }
    out[i] = 0;
}

// End the pedigree above the fixed scroll arrow at the bottom.
enum { PAPER_SIRE_Y = 97, PAPER_DAM_Y = 138, PAPER_PARENT_HEIGHT = 39 };
static void paper_bands(u32 *panel, int x, int y, int width) {
    hd_paper_rule(panel, x, y + PAPER_SIRE_Y, width);
    hd_paper_rule(panel, x, y + PAPER_DAM_Y, width);
}

void *hd_paper_dam(u32 *panel, int x, int y, const char *name) {
    name = translated_horse_name(name);
    if (paper_count < PAPER_FIELD) paper_remember(paper_horses[paper_count].dam, name);
    return paper_label(panel, x - 6, y - 17 + PAPER_DAM_Y + 1, name, 60, PAPER_PARENT_HEIGHT, 11, 3);
}

void *hd_paper_sire(u32 *panel, int x, int y, const char *name) {
    name = translated_horse_name(name);
    if (paper_count < PAPER_FIELD) paper_remember(paper_horses[paper_count].sire, name);
    return paper_label(panel, x - 42, y - 17 + PAPER_SIRE_Y + 1, name, 60, PAPER_PARENT_HEIGHT, 11, 3);
}

void *hd_paper_origin(u32 *panel, int x, int y, const u8 *mark) {
    static const char *const labels[] = {"Import", "Visitor", "Ex-NAR", "NAR"};
    if (mark && mark[0] == 0xf0 && mark[1] >= 0x41 && mark[1] <= 0x44)
        return paper_label(panel, x - 20, y - 3, labels[mark[1] - 0x41], 60, 18, 10, 1);
    return paper_draw(panel, x, y, (const char *)mark);
}

void *hd_paper_runner(u32 *panel, int x, int y, const char *name) {
    x -= 20;
    y -= 28;
    if (paper_count < PAPER_FIELD) {
        struct PaperHorse *r = &paper_horses[paper_count++];
        r->x = x;
        r->fact_y = 0;
        paper_remember(r->name, name);
    }
    paper_bands(panel, x, y, 60);
    // Leave the existing origin and status marks above the name.
    return paper_label(panel, x, y + 21, name, 60, PAPER_SIRE_Y - 22, 14, 5);
}

void *hd_paper_race(u32 *panel, int x, int y, const char *name) {
    y -= 56;
    paper_bands(panel, x, y, 68);
    paper_label(panel, x, y + PAPER_SIRE_Y + 1, "Sire", 68, PAPER_PARENT_HEIGHT, 12, 1);
    paper_label(panel, x, y + PAPER_DAM_Y + 1, "Dam", 68, PAPER_PARENT_HEIGHT, 12, 1);
    return paper_label(panel, x, y + 51, name, 68, PAPER_SIRE_Y - 52, 12, 4);
}

// The original sheet pans without a cursor. Square advances within the
// visible columns. Never allocate or free render objects during scrolling.
static int paper_visible(int i, int scroll) {
    int x = paper_horses[i].x - scroll;
    return x >= 15 && x + 60 <= 625;
}

static void paper_footer(int index, u32 *sheet) {
    char line[PAPER_SLOTS + 1];
    unsigned n = 0, width = 0;
    if (index >= 0) {
        const struct PaperHorse *r = paper_horses + index;
        unsigned no = paper_count - index;
        const char *action = "Next horse    #";
        while (*action) line[n++] = *action++;
        if (no >= 10) line[n++] = '1';
        line[n++] = '0' + no % 10;
        const char *parts[] = {"  ", r->name, "    Sire  ", r->sire, "    Dam  ", r->dam};
        for (int j = 0; j < 6; ++j)
            for (const u8 *p = (const u8 *)parts[j]; *p && n < PAPER_SLOTS - 1; p += paper_unit(p))
                line[n++] = *p >= 32 && *p < 127 ? *p : '?';
        for (unsigned j = 0; j < n; ++j) width += paper_advance(line[j]);
    }
    int size = 13;
    while (size > 1 && width * size > 520 * 1024) --size;
    unsigned slot = 0, pen = 0;
    if (index >= 0 && paper_slots[0]) {
        // The footer's native Back prompt has its glyphs at y = 414.
        paper_quad(paper_slots[slot++], 14, 412, 15, 15, hd_paper_icons[1]);
        for (unsigned j = 0; j < n; ++j) {
            u8 c = line[j];
            if (c != ' ' && paper_slots[slot])
                paper_quad(paper_slots[slot++], 32 + (pen * size + 512) / 1024, 412,
                           size, 14, hd_dialogue_tiles[c - '!'][0]);
            pen += paper_advance(c);
        }
    }
    for (; slot < PAPER_SLOTS && paper_slots[slot]; ++slot)
        paper_quad(paper_slots[slot], 14, 412, 1, 1, hd_paper_icons[0]);
    // The game moves each leaf on scroll. Rebase only on a new selection.
    if (paper_pointer)
        paper_quad(paper_pointer, index >= 0 ? paper_horses[index].x + 43 - sheet[0x130 / 4] : 0,
                   187 - sheet[0x134 / 4],
                   10, 10, hd_paper_icons[index >= 0 ? 2 : 0]);
    if (paper_fact_pointer) {
        int y = index >= 0 ? paper_horses[index].fact_y : 0;
        paper_quad(paper_fact_pointer, y ? paper_horses[index].x + 44 - sheet[0x130 / 4] : 0,
                   y + 13 - sheet[0x134 / 4], 10, 10, hd_paper_icons[y ? 2 : 0]);
    }
}

void hd_paper_start(u32 *sheet, u32 *footer) {
    void (*const create)(u32 *) = (void *)(0x08803f40 + 0x3ce1f8);
    paper_count = paper_facts = 0;
    paper_active = -2;
    create(sheet);
    void *pointer = paper_draw(sheet, 0, 228, "v");
    paper_pointer = pointer ? *(u8 **)pointer : 0;
    pointer = paper_facts ? paper_draw(sheet, 0, 228, "v") : 0;
    paper_fact_pointer = pointer ? *(u8 **)pointer : 0;
    // Short runs stay within the native text object's bounds. The footer
    // owns these leaves and destroys them with the stock Back prompt.
    unsigned n = 0;
    while (n < PAPER_SLOTS) {
        void *node = paper_draw(footer, 7, 4, "000000000000000000000000");
        u8 *leaf = node ? *(u8 **)node : 0;
        if (!leaf) break;
        while (leaf && n < PAPER_SLOTS) {
            paper_slots[n++] = leaf;
            leaf = *(u8 **)(leaf + 0x40);
        }
    }
    while (n < PAPER_SLOTS) paper_slots[n++] = 0;
}

void hd_paper_update(u32 *sheet, unsigned pressed) {
    void (*const update)(u32 *) = (void *)(0x08803f40 + 0x3cecbc);
    int scroll = sheet[0x130 / 4];
    int i = paper_active;
    if (i < 0 || !paper_visible(i, scroll) || (pressed & 0x8000)) {
        int next = -1;
        if (i < 0) i = paper_count;
        for (int j = 0; j < paper_count; ++j) {
            if (--i < 0) i = paper_count - 1;
            if (paper_visible(i, scroll)) { next = i; break; }
        }
        if (next != paper_active) {
            paper_active = next;
            paper_footer(next, sheet);
        }
    }
    update(sheet);
}

// Bypass the short temporary copies while the lookup result is still live.
const char *hd_paper_name(void *unused, const char *name) {
    (void)unused;
    return name;
}

const char *hd_paper_offspring(u32 sire, u32 slot) {
    const char *(*const lookup)(u32, u32, u32) = (void *)(0x08803f40 + 0xa05a8);
    const char *latin = lookup(sire, slot, 1);
    return horse_cells(translated_horse_name(latin && *latin ? latin : lookup(sire, slot, 0)));
}

void hd_paper_history(u32 *panel, int x, int y, unsigned slot) {
    void (*const history)(u32 *, int, int, unsigned) = (void *)(0x08803f40 + 0x3d3380);
    paper_fact_no = slot + 1;
    history(panel, x, y, slot);
}

// The key is built after the runners. Mixed fields still need the two
// past-start headings for the columns that contain actual form.
void *hd_paper_history_key(u32 *panel, int x, int y, const char *text) {
    if (paper_facts && paper_facts == paper_count) {
        int first = text[0] == '2';
        return paper_label(panel, x - 12, y - (first ? 16 : 24),
                           first ? "Pedigree" : "Detail", 68, 96, 11, 1);
    }
    return paper_draw(panel, x, y, text);
}

// The top number is offscreen at this point. Repeat it above the fact
// and keep the divider level with the other runners' past starts.
void *hd_paper_fact_heading(u32 *panel, int x, int y, const char *label) {
    x -= 32;
    if (paper_count && paper_count <= PAPER_FIELD && paper_fact_no <= PAPER_FIELD) {
        char number[4] = {'#', 0, 0, 0};
        if (paper_fact_no >= 10) number[1] = '1';
        number[paper_fact_no >= 10 ? 2 : 1] = '0' + paper_fact_no % 10;
        paper_horses[paper_count - 1].fact_y = y;
        ++paper_facts;
        paper_label(panel, x, y + 5, number, 60, 26, 12, 1);
    }
    hd_paper_rule(panel, x, y + 96, 60);
    return paper_label(panel, x, y + 31, label, 60, 60, 11, 3);
}

void *hd_paper_fact_value(u32 *panel, int x, int y, const char *value) {
    return paper_label(panel, x - 12, y + 98, value, 60, 90, 13, 6);
}

void *hd_paper_cell(u32 *panel, int x, int y, const char *name) {
    void *(*const draw)(void *, int, int, const char *) = (void *)0x08820e9c;
    u32 full = panel[2], narrow = panel[3];
    if (!name) name = "";
    u32 fit = fit_font(name, 12, 7, 12, 34);
    panel[2] = (fit >> 8) & 255;
    panel[3] = fit & 255;
    void *result = draw(panel, x + 1, y, name);
    panel[2] = full;
    panel[3] = narrow;
    return result;
}

// The two recent starts have only 34px per race. Keep the full names
// in the odds window and race header.
void *hd_paper_form(u32 *panel, int x, int y, const char *race) {
    static const struct EnglishName short_names[] = {
        {"Hanshin Daishoten", "Hanshin D."},
        {"Osaka-Hamburg C.", "Osaka-H."},
        {"Osaka-Hamburg Cup", "Osaka-H."},
        {"Nikkei Shinshun", "Nikkei Sh."},
        {"American JCC", "AJCC"},
        {"Arima Kinen", "Arima K."},
        {"Kyoto Kinen", "Kyoto K."},
    };
    for (unsigned i = 0; race && i < sizeof(short_names)/sizeof(short_names[0]); ++i) {
        const char *label = named_record(race, short_names + i);
        if (label) return hd_paper_cell(panel, x, y, label);
    }
    return hd_paper_cell(panel, x, y, race);
}

extern void *hd_allocate_dialogue_slots(unsigned bytes);
extern void *hd_new_dialogue_glyph(void *parent);

enum {
    DIALOGUE_ROWS = 4, DIALOGUE_COLUMNS = 96, DIALOGUE_INLINE_COLUMNS = 33,
    DIALOGUE_PEN_LIMIT = 676, DIALOGUE_FRACTION = 64,
};

struct DialogueSlots {
    // These fields occupy the end of the stock inline glyph array.
    int remainder;
    void **glyphs;
    unsigned columns;
    u32 panel_fields[4];
    unsigned count;
    unsigned row;
    int pen;
    unsigned screen_row;
    unsigned oldest_row;
};

static struct DialogueSlots *dialogue_slots(void *dialogue) {
    return (void *)((u8 *)dialogue + 0x220);
}

void hd_initialize_dialogue_slots(void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    slots->remainder = 0;
    slots->glyphs = 0;
    slots->columns = 0;
    slots->count = 0;
    slots->row = 0;
}

void hd_create_dialogue_slots(void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    void *parent = *(void **)((u8 *)dialogue + 8);
    slots->glyphs = hd_allocate_dialogue_slots(DIALOGUE_ROWS * DIALOGUE_COLUMNS * sizeof(void *));
    slots->columns = slots->glyphs ? DIALOGUE_COLUMNS : DIALOGUE_INLINE_COLUMNS;
    if (!slots->glyphs)
        slots->glyphs = (void **)((u8 *)dialogue + 12);
    slots->remainder = 0;
    for (unsigned i = 0; i < DIALOGUE_ROWS * slots->columns; ++i)
        slots->glyphs[i] = hd_new_dialogue_glyph(parent);
}

void hd_destroy_dialogue_slots(void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    void (*const release)(void *) = (void *)0x08c31948;
    // The stock parent owns and has already destroyed the glyph sprites.
    if (slots->columns == DIALOGUE_COLUMNS)
        release(slots->glyphs);
    hd_initialize_dialogue_slots(dialogue);
}

void *hd_dialogue_slot(void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    return slots->glyphs[slots->row * slots->columns + slots->count];
}

void hd_place_dialogue_glyph(void *container, void *dialogue, unsigned glyph) {
    u8 *sprite = *(u8 **)container;
    if (!sprite || glyph - '!' >= 94 || *(u16 *)(sprite + 0x44) != glyph)
        return;

    struct DialogueSlots *slots = dialogue_slots(dialogue);
    short *x = (short *)(sprite + 0x1c);
    // The stock sprite floors X after converting layout units to native
    // pixels. Use that origin, then keep the pen's fraction in the tile.
    int origin = (5 * (*x - slots->pen) + 256) / 8;
    int precise = slots->pen * DIALOGUE_FRACTION + (slots->pen ? slots->remainder : 0);
    unsigned eighths = (5 * precise + DIALOGUE_FRACTION / 2) / DIALOGUE_FRACTION;
    // Four texels of left padding retain the lowercase j's overhang.
    int quad = origin + (int)(eighths / 8) - 2;
    int scaled = (quad - 32) * 8;
    *x = (scaled + (scaled > 0 ? 4 : 0)) / 5;
    *(u16 *)(sprite + 0x20) = 16;
    *(const u8 **)(sprite + 0x4c) = hd_dialogue_tiles[glyph - '!'][eighths % 8];
}

void hd_reset_dialogue_slots(void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    void (*const hide)(void *) = (void *)0x08c29c2c;
    for (unsigned i = 0; i < DIALOGUE_ROWS * slots->columns; ++i)
        hide(slots->glyphs[i]);
    slots->remainder = 0;
}

void hd_scroll_dialogue_slots(void *dialogue, int preserve_oldest) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    void (*const hide)(void *) = (void *)0x08c29c2c;
    void (*const move)(void *, int, int) = (void *)0x08c29734;
    for (unsigned row = 0; row < DIALOGUE_ROWS; ++row) {
        for (unsigned column = 0; column < slots->columns; ++column) {
            void *glyph = slots->glyphs[row * slots->columns + column];
            if (row == slots->oldest_row && !preserve_oldest)
                hide(glyph);
            move(glyph, 0, -4);
        }
    }
}

static int printable(unsigned glyph) {
    return glyph - ' ' < 95;
}

static int dialogue_advance(unsigned glyph, unsigned following) {
    int adjustment = printable(following) ? 4 * hd_dialogue_kerning[glyph - ' '][following - ' '] : 0;
    return hd_dialogue_advances[glyph - ' '] + adjustment;
}

int hd_dialogue_before_glyph(int predicted, unsigned glyph, unsigned following, void *dialogue) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    int (*const stock)(int, unsigned, unsigned) = (void *)0x0882e95c;
    if (slots->count >= slots->columns)
        return 1;
    if (printable(glyph)) {
        int pen = slots->pen * DIALOGUE_FRACTION + (slots->pen ? slots->remainder : 0);
        return slots->count && pen + hd_dialogue_advances[glyph - ' '] > DIALOGUE_PEN_LIMIT * DIALOGUE_FRACTION;
    }
    return stock(predicted, glyph, following);
}

int hd_dialogue_update_pen(void *dialogue, int stock_advance, unsigned glyph, unsigned following) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    int (*const stock)(int, unsigned, unsigned) = (void *)0x0882ea74;
    if (!printable(glyph)) {
        slots->remainder = 0;
        return slots->count >= slots->columns || stock(slots->pen, glyph, following);
    }
    int previous = slots->pen - 8 * stock_advance / 5;
    int precise = previous * DIALOGUE_FRACTION + (previous ? slots->remainder : 0)
                  + dialogue_advance(glyph, following);
    int pen = (precise + DIALOGUE_FRACTION / 2) / DIALOGUE_FRACTION;
    slots->pen = pen;
    slots->remainder = precise - pen * DIALOGUE_FRACTION;
    return slots->count >= slots->columns;
}

static int sentence_stop(u8 glyph) {
    return glyph == '.' || glyph == '!' || glyph == '?';
}

static int closes_quote(u8 glyph) {
    return glyph == '"' || glyph == '\'' || glyph == ')' || glyph == ']';
}

static const u8 *skip_dialogue_controls(const u8 *p) {
    // These commands switch formatting or insert a wait without drawing a glyph.
    while (*p == 0x1b) {
        if (p[1] == 'C' && p[2])
            p += 3;
        else if (p[1] == 'K' || p[1] == 'H' || p[1] == 'V' || p[1] == 'W')
            p += 2;
        else
            break;
    }
    return p;
}

static int move_dialogue_run(const u8 *next, const u8 *end, unsigned occupied, unsigned columns, int pen) {
    int width = 0;
    unsigned count = 0;
    for (const u8 *p = next; p < end; p = skip_dialogue_controls(p + 1)) {
        width += dialogue_advance(*p, p + 1 < end ? p[1] : 0);
        ++count;
    }
    int limit = DIALOGUE_PEN_LIMIT * DIALOGUE_FRACTION;
    return count && count <= columns && width <= limit &&
           (pen + width > limit || occupied + count > columns);
}

int hd_dialogue_break(void *dialogue, const u8 *next, const u8 *start) {
    struct DialogueSlots *slots = dialogue_slots(dialogue);
    int current = slots->pen * DIALOGUE_FRACTION + slots->remainder;
    const u8 *previous = next - 1; // The caller has just drawn a space.
    next = skip_dialogue_controls(next);
    if (slots->count < 2 || *next <= ' ' || *next > '~')
        return 0;

    const u8 *end = next;
    for (unsigned count = 0; count <= slots->columns && *end > ' ' && *end <= '~'; ++count)
        end = skip_dialogue_controls(end + 1);
    if (move_dialogue_run(next, end, slots->count, slots->columns, current))
        return 1;

    if (previous > start && closes_quote(previous[-1]))
        --previous;
    if (previous <= start || !sentence_stop(previous[-1]) ||
        ((*next < 'A' || *next > 'Z') && *next != '"'))
        return 0;

    const u8 *p = next;
    for (unsigned count = 0; count < slots->columns && *p >= ' ' && *p <= '~'; ++count, p = skip_dialogue_controls(p + 1)) {
        if (!sentence_stop(*p))
            continue;
        end = skip_dialogue_controls(p + 1);
        if (closes_quote(*end))
            end = skip_dialogue_controls(end + 1);
        if (*end == ' ' || *end == '\n' || !*end)
            return move_dialogue_run(next, end, slots->count, slots->columns, current);
    }
    return 0;
}

typedef void *(*draw_fn)(void *sprite, void *context);
static const u32 atlas = 0x08d06400;
static const u32 stock_draw = 0x08c25590;

static u32 fingerprint(const u8 *texture) {
    const u32 *pixels = (const u32 *)texture;
    u32 hash = 2166136261u;
    for (int i = 0; i < 128; ++i) {
        const u32 value = hash ^ pixels[i];
        // Allegrex uses HI/LO multiplication rather than MIPS32 MUL.
        __asm__("multu %1, %2\n\tmflo %0" : "=r"(hash) : "r"(value), "r"(16777619u) : "hi", "lo");
    }
    return hash;
}

static void set_region(u16 *sprite, u16 x, u16 width, u16 height) {
    sprite[14] = x;
    sprite[16] = width;
    sprite[18] = 8;
    sprite[19] = 8;
    sprite[20] = width * 32 + 8;
    sprite[21] = height * 32 + 8;
}

__attribute__((section(".text.entry")))
void *hd_draw(u16 *sprite, void *context, u32 adjustment, draw_fn draw) {
    (void)adjustment;
    if ((u32)draw != stock_draw)
        return draw(sprite, context);
    const u16 width = sprite[16], height = sprite[17];
    if (sprite[26] == 0xffff ||
        (!hd_sprite_size(width, height) &&
         !(width == 12 && height == 12 && sprite[18] == 216 && sprite[19] == 1432)))
        return draw(sprite, context);

    const u32 *entries = *(const u32 **)(atlas + 0x40);
    if (entries == 0)
        return draw(sprite, context);
    const u32 source = entries[sprite[26] * 2];
    if (source == 0)
        return draw(sprite, context);
    const u8 *texture = *(const u8 **)(source + 0x50);
    if (texture == 0)
        return draw(sprite, context);
    const u32 signature = fingerprint(texture + 16);
    if (signature == 0x9280a263 && width == 12 && height == 12 &&
        sprite[18] == 216 && sprite[19] == 1432) {
        // The Nicks atlas draws each star at full size with the same UVs.
        // Fit all nine stars into the right side of the branch column.
        u16 copy[32];
        for (int word = 0; word < 32; ++word)
            copy[word] = sprite[word];
        copy[15] += 4;
        copy[16] = copy[17] = 6;
        return draw(copy, context);
    }
    for (u32 index = 0; index < hd_sprite_count; ++index) {
        const struct HdSprite *candidate = &hd_sprites[index];
        if (candidate->signature != signature || candidate->source_v != sprite[19] ||
            candidate->source_u != sprite[18] ||
            candidate->width != width || candidate->height != height)
            continue;

        u16 copy[32];
        for (int word = 0; word < 32; ++word)
            copy[word] = sprite[word];
        const u16 first = candidate->first_width;
        // The compact jockey style labels grow leftward into their margin.
        u16 x = first > width ? sprite[14] - (first - width) * 8 / 5 : sprite[14];
        set_region(copy, x, first, height);
        u32 log_height = height > 128 ? 9 : height > 64 ? 8 : height > 32 ? 7 : 6;
        hd_bind(candidate->first, candidate->palette, 1u << candidate->log_width,
                candidate->log_width, log_height);
        void *result = draw(copy, context);
        if (candidate->second) {
            // 240 native pixels correspond to 384 of the game's layout units.
            set_region(copy, sprite[14] + 384, width - first, height);
            u32 second_log_width = width > 368 ? 9 : width > 304 ? 8 : 7;
            hd_bind(candidate->second, candidate->palette, 1u << second_log_width,
                    second_log_width, log_height);
            result = draw(copy, context);
        }
        // The stock binder skips repeat binds. Invalidate its last-page key
        // so the next stock sprite always restores its own texture.
        *(u16 *)(atlas + 0x5c) = 0xffff;
        return result;
    }
    return draw(sprite, context);
}

