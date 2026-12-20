# pygyre.render_font — CJK/Cyrillic-safe matplotlib defaults.
import matplotlib.font_manager as fm


def configure_matplotlib():
    import matplotlib.pyplot as plt

    for p in (
        "/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            fm.fontManager.addfont(p)
        except Exception:
            pass
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Noto Sans SC"]
    plt.rcParams["axes.unicode_minus"] = False
    return plt
