import resvg_py

print("This tool exports the graphics SVGs into various pixel sized PNGs. These graphics are all square.")
formats = input("Enter the pixel sizes for export (Even, comma separated): ")

sizes_to_export = [int(f) for f in formats.split(",")]

svgs = [
    "next.svg",
    "pause.svg",
    "previous.svg",
    "play.svg",
    "settings.svg",
    "volume0.svg",
    "volume1.svg",
    "volume2.svg",
    "volume3.svg",
    "volumeMute.svg"
]

def exportSize(size: int):

    if size % 2 != 0:
        raise ValueError("Input size is not even!")

    for svg in svgs:
        
        svgname = svg.split(".")[0]
        print(f"SVG Name: {svgname}")

        with open("./graphics/" + svg, "r", encoding="utf-8") as f:
            print("Reading ./graphics/{svg}")
            svg = f.read()
            
        
        with open(f"./graphics/png_out/{svgname}_{size}.png", "wb") as out:
            out.write(
                resvg_py.svg_to_bytes(
                    svg,
                    width=size,
                    height=size
                )
            )
            print(f"Saved ./graphics/png_out/{svgname}_{size}.png")

for size in sizes_to_export:
    exportSize(size)