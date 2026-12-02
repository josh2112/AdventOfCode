import subprocess

from PIL import ImageShow


# Use mspaint for [PIL Image].show(). Most visualizations will be small and
# discrete and we don't want them blurred when zoomed in.
class PaintViewer(ImageShow.Viewer):
    format = "PNG"

    def show_file(self, path, **options):
        subprocess.Popen(["mspaint", path])
        return 1


ImageShow.register(PaintViewer(), order=-1)
