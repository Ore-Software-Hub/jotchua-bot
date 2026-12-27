import random

import discord


def pick_color():
    colors = [
        0x4FFF4D,
        0x07A6EB,
        0x843AF2,
        0xAB163E,
        0xF05716,
        0xF5FF33,
        0x520808,
        0xFF00EE,
    ]
    return random.choice(colors)


def embed_msg(
    icon_header: str = None,
    title_header: str = None,
    title_content: str = None,
    desc_content: str = None,
    img_content: str = None,
    footer: str = None,
):
    # color = 0x4fff4d #cor da barra lateral
    color = pick_color()
    embed_box = discord.Embed(
        title=title_content, description=desc_content, color=color
    )

    if title_header is not None:
        author = {"name": title_header}
        if icon_header is not None:
            author["icon_url"] = str(icon_header)
        embed_box.set_author(**author)
    if footer is not None:
        embed_box.set_footer(text=footer)
    if img_content:
        embed_box.set_image(url=img_content)

    return embed_box


def split_lines(lines: list[str], limit: int) -> list[str]:
    """Divide listagens em mensagens sem descartar linhas nem exceder o limite."""
    pages = []
    page = ""
    for line in lines:
        chunks = [
            line[index : index + limit] for index in range(0, len(line), limit)
        ] or [""]
        for chunk in chunks:
            candidate = f"{page}\n{chunk}" if page else chunk
            if len(candidate) > limit:
                pages.append(page)
                page = chunk
            else:
                page = candidate
    if page:
        pages.append(page)
    return pages
