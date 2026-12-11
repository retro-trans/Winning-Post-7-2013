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

static int same_name(const u8 *source, const u8 *expected) {
    for (int i = 0; i < 8; ++i) {
        if (source[i] != expected[i])
            return 0;
        if (expected[i] == 0)
            return 1;
    }
    return 0;
}

const char *hd_person_name(const u8 *surname, const u8 *given) {
    if (surname[0] < 0x80 || given[0] < 0x80)
        return 0;
    for (u32 i = 0; i < hd_person_name_count; ++i) {
        const struct PersonName *person = &hd_person_names[i];
        if (same_name(surname, person->surname) && same_name(given, person->given))
            return person->display;
    }
    return 0;
}

const char *hd_script_surname(u32 person) {
    const u8 *(*const surname)(u32) = (void *)0x088a0570;
    const u8 *(*const given_name)(u32) = (void *)0x088a059c;
    const u8 *original = surname(person);
    const u8 *given = given_name(person);
    const char *display = original && given ? hd_person_name(original, given) : 0;
    if (!display)
        return (const char *)original;
    const char *last_word = display;
    for (const char *letter = display; *letter; ++letter)
        if (*letter == ' ')
            last_word = letter + 1;
    return last_word;
}

struct EnglishName {
    const char *source;
    const char *english;
};

extern const struct EnglishName hd_farm_names[25], hd_sire_lines[60];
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

static const char *named_record(const char *stock, const struct EnglishName *record) {
    for (const char *expected = record->source; *expected == *stock; ++expected, ++stock)
        if (!*expected)
            return record->english;
    return 0;
}

const char *hd_course_record_name(u32 record) {
    const char *(*const lookup)(u32) = (void *)0x0889861c;
    const char *stock = lookup(record);
    if (!stock || !*stock)
        return stock;
    for (u32 index = 0; index < hd_course_record_count; ++index) {
        const char *english = named_record(stock, &hd_course_record_names[index]);
        if (english)
            return english;
    }
    return stock;
}

const char *hd_horse_display_name(u32 horse, u32 latin) {
    const char *(*const lookup)(u32, u32) = (void *)0x08843858;
    const char *stock = lookup(horse, latin);
    const struct EnglishName sweet_angelet = {"Suito Anjule", "Sweet Angelet"};
    const char *english = stock && horse == 0x806 ? named_record(stock, &sweet_angelet) : 0;
    return english ? english : stock;
}

const char *hd_stallion_farm(u32 farm) {
    const char *(*const lookup)(u32) = (void *)0x08850134;
    const char *stock = lookup(farm);
    const char *english = stock && farm < 25 ? named_record(stock, &hd_farm_names[farm]) : 0;
    return english ? english : stock;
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
    const struct EnglishName taihei = {"\x91\xe5\x95\xbd" "Farm", "Taihei Stud Farm"};
    const char *english = named_record(stock, &taihei);
    return english ? english : stock;
}

const char hd_auctioneer_name[] = "Auctioneer";
const char hd_factors_off[] = "Off";
const char hd_auction_bid[] = "Bid";
const char hd_auction_withdraw[] = "Withdraw";
const char hd_auction_buy_now[] = "Buy Now";
const char hd_racehorse_foal_format[] = "%s '%02d";
const char hd_racehorse_record_format[] = "Starts %d  Wins %d";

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

const char *hd_bred_horse(u32 horse) {
    const char *(*const lookup)(u32) = (void *)0x0885a248;
    const char *stock = lookup(horse);
    const struct EnglishName meiner_louvre = {
        "\x83\x7d\x83\x43\x83\x6c\x83\x8b\x83\x8b\x81\x5b\x83\x75\x83\x8b",
        "Meiner Louvre",
    };
    const char *english = stock ? named_record(stock, &meiner_louvre) : 0;
    return english ? english : stock;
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
    const char *stock = lookup(horse, latin);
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
    int tall = height;
    int (*const measure)(const char *, int, int, void *) = (void *)0x08c284ec;
    if (text) {
        while (size > 1 && measure(text, wide, size, 0) > limit) {
            --size;
            wide = (full * size + narrow / 2) / narrow;
            tall = (height * size + narrow / 2) / narrow;
        }
    }
    return (u32)tall << 16 | (u32)wide << 8 | (u32)size;
}

u32 hd_roster_name_size(const char *text, int full, int narrow, int width) {
    // The list lays out columns in 5/8-width units. The text measurement
    // already uses screen pixels. Keep a six-pixel gutter including overhang.
    return fit_font(text, full, narrow, 16, (width + 16) * 5 / 8 - 6);
}

void hd_fit_stallion_font(u32 *panel, const char *text, int width, int pedigree) {
    // Leave room for the overhang before the stock horizontal fit check.
    const int limit = width - 3;
    int height = panel[4];
    if (pedigree && height == 6)
        height = 8;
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

int hd_owner_edit(u8 *field, u32 flags, u32 clear, u32 kind) {
    // The editor uses two bytes per cell. The owner record uses seven
    // bytes for each name and seventeen for the form of address.
    unsigned cells = kind == OWNER_NICKNAME_MODE ? OWNER_NICKNAME_CELLS : OWNER_NAME_BYTES;
    unsigned limit = kind == OWNER_NICKNAME_MODE ? OWNER_NICKNAME_BYTES : OWNER_NAME_BYTES;
    void (*const clear_bytes)(void *, unsigned, unsigned) = (void *)0x08bfde9c;
    u8 scratch[2 * OWNER_NICKNAME_CELLS + 1];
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

const char *hd_stakes_age_group(u32 group) {
    static const char *const names[] = {"2yo", "2yo+", "3yo", "3yo+", "4yo+"};
    return group < sizeof(names) / sizeof(names[0]) ? names[group] : "";
}

const char *hd_stakes_grade(u32 race) {
    static const char *const grades[] = {"G1", "G2", "G3"};
    static const char *const jpn_grades[] = {"Jpn1", "Jpn2", "Jpn3"};
    const u8 *(*const lookup)(u32) = (void *)0x0887aaec;
    const u8 *stock = lookup(race);
    if (!stock)
        return "";
    const int local = stock[0] == 0xf0 && stock[1] == 0x8a;
    if (local || (stock[0] == 0x82 && stock[1] == 0x66)) {
        const u8 *level = stock + 2;
        if (level[0] == 0x87 && level[1] >= 0x54 && level[1] <= 0x56)
            return (local ? jpn_grades : grades)[level[1] - 0x54];
    }
    return (const char *)stock;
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
    if (!((width == 156 && height == 26) || (width == 288 && height == 235) ||
          ((width == 58 || width == 74 || width == 26) && height == 18) ||
          (width == 22 && height == 15) || (width == 216 && height == 76) ||
          (width == 296 && height == 94) || (width == 33 && height == 14) ||
          ((width == 60 || width == 102) && height == 56) || (width == 165 && height == 86) ||
          (width == 480 && (height == 32 || height == 256)) || (width == 37 && height == 18) ||
          (width == 144 && height == 46) || (width == 15 && height == 46) ||
          (height == 14 && (width == 21 || width == 25 || width == 26 || width == 28 ||
                            width == 30 || width == 31 || width == 32 || width == 40 || width == 58)) ||
          (width == 36 && height == 17) || (width == 40 && height == 46) ||
          (width == 45 && height == 16) || (width == 28 && height == 13) ||
          (height == 14 && (width == 56 || width == 64 || width == 68)) ||
          (height == 15 && (width == 44 || width == 65)) ||
          (width == 12 && height == 12 && sprite[18] == 216 && sprite[19] == 1432) ||
          (width == 40 && height == 15) || (width == 48 && height == 14) ||
          (width == 40 && height == 16) ||
          ((width == 20 || width == 33 || width == 34 || width == 35 || width == 48 || width == 49 || width == 50 ||
            width == 52 || width == 75 || width == 80) && height == 20)) ||
        sprite[26] == 0xffff)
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
            u32 second_log_width = width == 480 ? 9 : 7;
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

