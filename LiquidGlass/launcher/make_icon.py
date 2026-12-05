"""生成 icon.ico（不依赖第三方库，纯手写 ICO/BMP 结构）"""
import os
import struct

SIZE = 64
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")

# 橙色圆环 + 玻璃高光，0xBBGGRR 小端
def pixel(x, y):
    cx = cy = SIZE / 2
    r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if 20 <= r <= 26:                      # 圆环
        return (0x18, 0x7A, 0xFF, 0xFF)    # BGRA: 橙
    if r < 20:                             # 玻璃内芯
        return (0x33, 0x33, 0x33, 0x88)
    if 27 <= r <= 28:                      # 外细边
        return (0x99, 0x99, 0x99, 0xFF)
    return (0x00, 0x00, 0x00, 0x00)        # 透明


def main():
    # BITMAPINFOHEADER + XOR 位图 + AND 掩码
    xor = bytearray()
    for y in range(SIZE - 1, -1, -1):           # BMP 自底向上
        for x in range(SIZE):
            xor += bytes(pixel(x, y))
    and_mask = bytearray()
    for y in range(SIZE - 1, -1, -1):
        row = 0
        for x in range(SIZE):
            _, _, _, a = pixel(x, y)
            if a < 128:
                row |= 1 << (7 - (x % 8))
            if x % 8 == 7:
                and_mask.append(row)
                row = 0
        if SIZE % 8:
            and_mask.append(row)

    header = struct.pack("<IiiHHIIiiII", 40, SIZE, SIZE * 2, 1, 32, 0,
                         len(xor), 0, 0, 0, 0)
    image = header + bytes(xor) + bytes(and_mask)

    icondir = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", SIZE % 256 or 0, SIZE % 256 or 0,
                        0, 0, 1, 32, len(image), 6 + 16)
    with open(OUT, "wb") as f:
        f.write(icondir + entry + image)
    print(f"[OK] {OUT}  ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
