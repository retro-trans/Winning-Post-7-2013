/* Sparse NPJH50747 install-cache updater for the Windows preview builder.
 * Compile with PPSSPP v1.20.4's ext/libkirk include directory and sources.
 * amctrl.c supplies the same DNAS key used by its PGD reader.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

#include "amctrl.c"

enum {
    BLOCK_SIZE = 1024,
    BLOCK_COUNT = 434396,
    RECORD_SIZE = 16,
    HEADER_SIZE = 144,
};

static int make_mac(KirkState *kirk, u8 *data, int size, u8 *key, u8 *result) {
    MAC_KEY mac;
    return sceDrmBBMacInit(&mac, 1) || sceDrmBBMacUpdate(kirk, &mac, data, size) ||
           sceDrmBBMacFinal(kirk, &mac, result, key);
}

static int patch(FILE *output, uint32_t offset, u8 *data, uint32_t size) {
    return fwrite(&offset, 4, 1, output) == 1 && fwrite(&size, 4, 1, output) == 1 &&
           fwrite(data, 1, size, output) == size;
}

static int transform(FILE *iso, FILE *input, FILE *output, int64_t start) {
    KirkState kirk = {0};
    u8 header[HEADER_SIZE], opened[HEADER_SIZE], mac[RECORD_SIZE], block[BLOCK_SIZE];
    u8 *table = NULL;
    PGD_DESC *pgd = NULL, *reopened = NULL;
    uint32_t index, next = 0, changed = 0;
    size_t read_size;
    int result = 1;
    const int table_size = BLOCK_COUNT * RECORD_SIZE;

    if (_fseeki64(iso, start, SEEK_SET) || fread(header, 1, sizeof(header), iso) != sizeof(header) ||
        memcmp(header, "\0PGD", 4) || kirk_init(&kirk)) {
        goto cleanup;
    }
    memcpy(opened, header, sizeof(opened));
    pgd = pgd_open(&kirk, opened, 2, NULL);
    if (!pgd || !pgd->block_buf || pgd->drm_type != 1 || pgd->key_index != 1 ||
        pgd->block_size != BLOCK_SIZE || pgd->block_nr != BLOCK_COUNT ||
        pgd->data_size != BLOCK_SIZE * BLOCK_COUNT || pgd->data_offset != HEADER_SIZE ||
        pgd->table_offset != HEADER_SIZE + BLOCK_SIZE * BLOCK_COUNT) {
        goto cleanup;
    }
    table = malloc(table_size);
    if (!table || _fseeki64(iso, start + pgd->table_offset, SEEK_SET) ||
        fread(table, 1, table_size, iso) != table_size ||
        make_mac(&kirk, table, table_size, pgd->vkey, mac) || memcmp(mac, header + 0x60, sizeof(mac))) {
        goto cleanup;
    }

    while ((read_size = fread(&index, 1, sizeof(index), input)) != 0) {
        uint32_t offset, tag_offset;
        u8 *tag;
        if (read_size != sizeof(index) || index < next || index >= BLOCK_COUNT ||
            fread(block, 1, sizeof(block), input) != sizeof(block)) {
            goto cleanup;
        }
        next = index + 1;
        offset = pgd->data_offset + index * BLOCK_SIZE;
        tag_offset = pgd->table_offset + index * RECORD_SIZE;
        tag = table + index * RECORD_SIZE;
        if (_fseeki64(iso, start + offset, SEEK_SET) ||
            fread(pgd->block_buf, 1, BLOCK_SIZE, iso) != BLOCK_SIZE ||
            make_mac(&kirk, pgd->block_buf, BLOCK_SIZE, pgd->vkey, mac) ||
            memcmp(tag, mac, sizeof(mac)) ||
            pgd_decrypt_block(&kirk, pgd, index) != BLOCK_SIZE) {
            goto cleanup;
        }
        if (!memcmp(block, pgd->block_buf, BLOCK_SIZE)) {
            continue;
        }
        /* AMCTRL applies the same stream transformation in both directions. */
        memcpy(pgd->block_buf, block, BLOCK_SIZE);
        if (pgd_decrypt_block(&kirk, pgd, index) != BLOCK_SIZE ||
            make_mac(&kirk, pgd->block_buf, BLOCK_SIZE, pgd->vkey, tag) ||
            !patch(output, offset, pgd->block_buf, BLOCK_SIZE) ||
            !patch(output, tag_offset, tag, RECORD_SIZE)) {
            goto cleanup;
        }
        ++changed;
    }
    if (ferror(input)) {
        goto cleanup;
    }
    if (changed) {
        if (make_mac(&kirk, table, table_size, pgd->vkey, header + 0x60) ||
            make_mac(&kirk, header, 0x70, pgd->vkey, header + 0x70) ||
            make_mac(&kirk, header, 0x80, (u8 *)dnas_key1A90, header + 0x80)) {
            goto cleanup;
        }
        memcpy(opened, header, sizeof(opened));
        reopened = pgd_open(&kirk, opened, 2, pgd->vkey);
        if (!reopened || !patch(output, 0x60, header + 0x60, 0x30)) {
            goto cleanup;
        }
    }
    if (fflush(output)) {
        goto cleanup;
    }
    printf("%u install-cache blocks updated and authenticated.\n", changed);
    result = 0;

cleanup:
    pgd_close(reopened);
    pgd_close(pgd);
    free(table);
    return result;
}

int wmain(int argc, wchar_t **argv) {
    FILE *iso = NULL, *input = NULL, *output = NULL;
    wchar_t *end;
    int64_t offset;
    int result = 1;
    if (argc != 5) {
        fputs("Usage: install_cache ISO CACHE_OFFSET BLOCKS PATCHES\n", stderr);
        return 2;
    }
    offset = _wcstoi64(argv[2], &end, 10);
    if (!*end && offset > 0 && !(_wfopen_s(&iso, argv[1], L"rb")) &&
        !(_wfopen_s(&input, argv[3], L"rb")) && !(_wfopen_s(&output, argv[4], L"wbx"))) {
        result = transform(iso, input, output, offset);
    }
    if (iso) fclose(iso);
    if (input) fclose(input);
    if (output && fclose(output)) result = 1;
    if (result) fputs("The install cache could not be updated.\n", stderr);
    return result;
}
