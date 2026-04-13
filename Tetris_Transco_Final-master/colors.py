class Colors:
    dark_grey = (0, 46, 86)
    green = (98, 181, 90)
    red = (255, 0, 0)
    dark_red = (156, 16, 6)
    orange = (247, 170, 78)
    yellow = (237, 234, 4)
    purple = (156, 16, 6)
    cyan = (0, 116, 166)
    blue = (13, 64, 216)
    white = (255, 255, 255)
    dark_blue = (0, 46, 86)
    light_blue = (6, 117, 167)

    @classmethod
    def get_cell_colors(cls):
        return [cls.dark_grey, cls.green, cls.red, cls.orange, cls.yellow, cls.purple, cls.cyan, cls.blue]