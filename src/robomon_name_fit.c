#include "global.h"
#include "constants/characters.h"
#include "robomon_name_fit.h"
#include "window.h"

static const u8 sLetters[26][5] =
{
    {2,5,7,5,5}, {6,5,6,5,6}, {3,4,4,4,3}, {6,5,5,5,6},
    {7,4,6,4,7}, {7,4,6,4,4}, {3,4,5,5,3}, {5,5,7,5,5},
    {7,2,2,2,7}, {1,1,1,5,2}, {5,5,6,5,5}, {4,4,4,4,7},
    {5,7,7,5,5}, {5,7,7,7,5}, {2,5,5,5,2}, {6,5,6,4,4},
    {2,5,5,7,3}, {6,5,6,5,5}, {3,4,2,1,6}, {7,2,2,2,2},
    {5,5,5,5,7}, {5,5,5,5,2}, {5,5,7,7,5}, {5,5,2,5,5},
    {5,5,2,2,2}, {7,1,2,4,7},
};
static const u8 sDigits[10][5] =
{
    {7,5,5,5,7}, {2,6,2,2,7}, {6,1,2,4,7}, {6,1,2,1,6},
    {5,5,7,1,1}, {7,4,6,1,6}, {3,4,6,5,2}, {7,1,2,2,2},
    {2,5,2,5,2}, {2,5,3,1,6},
};

static u8 Advance(u8 ch, u8 spacing)
{
    return ch == CHAR_SPACE ? 2 : 3 + spacing;
}

static u16 Width(const u8 *start, const u8 *end, u8 spacing)
{
    u16 total = 0;
    while (start < end)
        total += Advance(*start++, spacing);
    return total > spacing ? total - spacing : 0;
}

static void DrawRow(u8 windowId, const u8 *start, const u8 *end, u8 x, u8 y, u8 width, u8 color, u8 spacing)
{
    static const u8 sSlash[5] = {1,1,2,4,4};
    static const u8 sHyphen[5] = {0,0,7,0,0};
    static const u8 sDot[5] = {0,0,0,0,2};
    static const u8 sQuestion[5] = {6,1,2,0,2};
    u16 offset = 0;
    while (start < end && offset < width)
    {
        u8 ch = *start++;
        const u8 *glyph = NULL;
        if (ch >= CHAR_A && ch <= CHAR_Z)
            glyph = sLetters[ch - CHAR_A];
        else if (ch >= CHAR_a && ch <= CHAR_z)
            glyph = sLetters[ch - CHAR_a];
        else if (ch >= CHAR_0 && ch <= CHAR_9)
            glyph = sDigits[ch - CHAR_0];
        else if (ch == CHAR_SLASH)
            glyph = sSlash;
        else if (ch == CHAR_HYPHEN)
            glyph = sHyphen;
        else if (ch == CHAR_PERIOD)
            glyph = sDot;
        else if (ch != CHAR_SPACE)
            glyph = sQuestion;

        if (glyph != NULL)
        {
            u8 row, col;
            for (row = 0; row < 5; row++)
                for (col = 0; col < 3 && offset + col < width; col++)
                    if (glyph[row] & (4 >> col))
                        FillWindowPixelRect(windowId, color, x + offset + col, y + row, 1, 1);
        }
        offset += Advance(ch, spacing);
    }
}

void DrawCompactRobomonName(u8 windowId, const u8 *name, u8 x, u8 y, u8 width, u8 color)
{
    const u8 *end = name, *p, *split = NULL, *second = NULL;
    u8 spacing;
    u16 balance;
    while (*end != EOS)
        end++;

    for (spacing = 1; ; spacing--)
    {
        if (Width(name, end, spacing) <= width)
        {
            DrawRow(windowId, name, end, x, y + 2, width, color, spacing);
            return;
        }
        balance = 0xFFFF;
        for (p = name + 1; p < end; p++)
        {
            u16 a, b, diff;
            if (*p != CHAR_SPACE || p + 1 == end)
                continue;
            a = Width(name, p, spacing);
            b = Width(p + 1, end, spacing);
            diff = a > b ? a - b : b - a;
            if (a <= width && b <= width && diff < balance)
            {
                split = p;
                second = p + 1;
                balance = diff;
            }
        }
        if (split != NULL || spacing == 0)
            break;
    }

    if (split == NULL)
    {
        // Also handle a single unusually long, unbroken name.
        split = name;
        while (split < end && Width(name, split + 1, spacing) <= width)
            split++;
        second = split;
    }
    DrawRow(windowId, name, split, x, y, width, color, spacing);
    DrawRow(windowId, second, end, x, y + 6, width, color, spacing);
}
