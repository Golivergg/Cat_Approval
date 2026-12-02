"""Imagens de perfil com recorte circular e iniciais como padrão."""

from hashlib import sha256
from io import BytesIO
from unicodedata import normalize

from PIL import Image, ImageDraw, ImageFont, ImageOps


TAMANHO_AVATAR = 120
CORES_AVATAR = (
    "#1565C0", "#2E7D32", "#6A1B9A", "#AD1457",
    "#00695C", "#C62828", "#455A64", "#BF360C",
)


def gerar_avatar(nome, foto=None):
    imagem = _carregar_foto(foto) if foto else None
    if imagem is None:
        imagem = _gerar_inicial(nome)

    mascara = Image.new("L", imagem.size)
    limite = TAMANHO_AVATAR - 1
    ImageDraw.Draw(mascara).ellipse((0, 0, limite, limite), fill=255)
    imagem.putalpha(mascara)

    with BytesIO() as saida:
        imagem.save(saida, format="PNG")
        return saida.getvalue()


def _carregar_foto(foto):
    try:
        with foto.open("rb") as arquivo, Image.open(arquivo) as original:
            imagem = ImageOps.exif_transpose(original)
            return ImageOps.fit(imagem, (TAMANHO_AVATAR, TAMANHO_AVATAR)).convert("RGBA")
    except (OSError, Image.DecompressionBombError):
        return None


def _gerar_inicial(nome):
    nome = normalize("NFC", nome.strip())
    inicial = next((letra.upper()[0] for letra in nome if letra.isalpha()), "?")
    indice = sha256(nome.casefold().encode("utf-8")).digest()[0] % len(CORES_AVATAR)
    imagem = Image.new("RGBA", (TAMANHO_AVATAR, TAMANHO_AVATAR), CORES_AVATAR[indice])
    desenho = ImageDraw.Draw(imagem)
    tamanho_fonte = round(TAMANHO_AVATAR * 0.55)
    fonte = _fonte_avatar(tamanho_fonte)
    if fonte is None:
        fonte = ImageFont.load_default(size=tamanho_fonte)
        inicial = normalize("NFKD", inicial)[0]

    esquerda, topo, direita, base = desenho.textbbox((0, 0), inicial, font=fonte)
    x = (TAMANHO_AVATAR - esquerda - direita) / 2
    y = (TAMANHO_AVATAR - topo - base) / 2
    desenho.text((x, y), inicial, font=fonte, fill="white")
    return imagem


def _fonte_avatar(tamanho):
    for arquivo in ("arial.ttf", "DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(arquivo, tamanho)
        except OSError:
            continue
    return None
