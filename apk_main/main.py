from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, PushMatrix, Rotate, PopMatrix, Rectangle, StencilPush, StencilUse, StencilPop
from kivy.core.text import Label as CoreLabel
import math
from animation import AnimatedArrows, PressureGaugeArrow, SimpleGaugeArrow, VSIArrow, AltimeterArrow, FlightDisplayCircle, MultiFunctionAnimation
from buttons import StartStopButton
class Tachometer(Widget):
    def __init__(self, canvas):
        self.canvas = canvas
    def draw_tachometer_static(self, x, y, size):
        with self.canvas:
            Color(0, 0, 0, 1)
            Ellipse(pos=(x, y), size=(size, size))
            Color(1, 1, 1, 1)
            labels = [("E", 0.3, 0.78), ("R", 0.63, 0.78), ("RPM", 0.4, 0.1)]
            for text, dx, dy in labels:
                self._draw_text(text, x + size * dx, y + size * dy, size * 0.11)
            center_x, center_y = x + size / 2, y + size / 2
            radius = size * 0.25
            Line(circle=(center_x - 107, center_y, radius, 30, 150), width=1.5)
            Line(circle=(center_x + 107, center_y, radius, 210, 330), width=1.5)
            values = [("110", -110, 30, -90, -5, 0.05), ("100", 153 - 2, -10, -95, 3, 0.03),
                      ("90", 170 + 10, -37, -95, -10, 0.03), ("80", 175 + 6, -70, -95, -10, 0.03),
                      ("70", 164 + 7, -98, -95, -10, 0.03), ("60", 148 + 6, -125, -95, -10, 0.03),
                      ("100", 153 + 85, -10, -95, 3, 0.03), ("90", 211 + 3, -37, -95, -10, 0.03),
                      ("80", 210.0005 + 2, -70, -95, -10, 0.03), ("70", 211 + 10, -98, -95, -10, 0.03),
                      ("60", 230 + 10, -125, -95, -10, 0.03), ("110", 35, 30, -90, -5, 0.05),
                      ("50", 55, -150, -30, -5, 0.05), ("50", 196, -150, -30, -5, 0.05)]
            text_radius = radius + 20
            for text, offset_x, offset_y, text_x_offset, text_y_offset, size_factor in values:
                angle_rad = math.radians(30 if offset_y >= 0 else 150)
                pos_x = (center_x + offset_x) + text_radius * math.cos(angle_rad)
                pos_y = (center_y + offset_y) + text_radius * math.sin(angle_rad)
                self._draw_text(text, pos_x + text_x_offset, pos_y + text_y_offset, size * size_factor)
        self.animated_arrows = AnimatedArrows(self.canvas, center_x, center_y, size)
    def _draw_text(self, text, x, y, font_size):
        label = CoreLabel(text=text, font_size=font_size, color=(1, 1, 1, 1))
        label.refresh()
        self.canvas.add(Rectangle(texture=label.texture, size=label.texture.size, pos=(x, y)))
class PressureGauge(Widget):
    def __init__(self, x, y, size, **kwargs):
        super().__init__(**kwargs)
        self.pos = (x, y)
        self.size = (size, size)
        self.draw_gauge()
        center_x = x + size / 2
        center_y = y + size / 2
        self.animated_arrow = PressureGaugeArrow(self.canvas, center_x, center_y, size / 2)
    def draw_gauge(self):
        with self.canvas:
            Color(0, 0, 0, 1)
            Ellipse(pos=self.pos, size=self.size)
            self.draw_color_arc()
            Color(1, 1, 1, 1)
            speeds_data = [("5", -160, -60), ("10", -165, 50), ("15", -100, 130), ("20", 0, 160),
                           ("25", 100, 130), ("30", 165, 50), ("35", 160, -60)]
            for text, dx, dy in speeds_data:
                self._draw_text(text, dx, dy, self.size[0] * 0.1)
            phrases_data = [("MANIFOLD PRESSURE", 0, 100), ("INCHES OF MERCURY", 0, -40),
                            ("CAUTION", 0, -70), ("DO NOT EXCEED HP TABLE LIMITS", 0, -90)]
            for text, dx, dy in phrases_data:
                self._draw_text(text, dx, dy, self.size[0] * 0.04)
    def draw_color_arc(self):
        center_x, center_y = self.x + self.size[0] / 2, self.y + self.size[1] / 2
        radius = self.size[0] / 2.1
        width = 10
        with self.canvas:
            Color(0, 1, 0, 0.5)
            Line(circle=(center_x, center_y, radius, -40, -13), width=width)
            Color(1, 1, 0, 0.5)
            Line(circle=(center_x, center_y, radius, -12, 15), width=width)
            Color(1, 0, 0, 0.5)
            Line(circle=(center_x, center_y, radius, 16, 42), width=width)
    def _draw_text(self, text, dx, dy, font_size):
        label = CoreLabel(text=text, font_size=font_size)
        label.refresh()
        text_pos = (self.x + self.size[0] / 2 + dx - label.texture.width / 2,
                    self.y + self.size[1] / 2 + dy - label.texture.height / 2)
        self.canvas.add(Rectangle(texture=label.texture, pos=text_pos, size=label.texture.size))
class SimpleGauge(Widget):
    def __init__(self, x, y, size, **kwargs):
        super().__init__(**kwargs)
        self.pos = (x, y)
        self.size = (size, size)
        self.draw_gauge()
        center_x = x + size / 2
        center_y = y + size / 2
        self.animated_arrow = SimpleGaugeArrow(self.canvas, center_x, center_y, size / 2)
    def draw_gauge(self):
        with self.canvas:
            Color(0, 0, 0, 1)
            Ellipse(pos=self.pos, size=self.size)
            Color(1, 1, 1, 1)
            center_x, center_y = self.x + self.size[0] / 2, self.y + self.size[1] / 2
            Line(circle=(center_x, center_y, self.size[0] / 4, 10, 230), width=2)
            Line(circle=(center_x, center_y, self.size[0] / 4, 230, 320), width=2)
            speeds_data = [("20", 60, 165), ("30", 130, 120), ("40", 170, 45), ("50", 165, -35),
                           ("60", 135, -105), ("70", 80, -155), ("80", 15, -175), ("90", -68, -160),
                           ("100", -120, -120), ("110", -145, -70), ("120", -170, -25), ("130", -165, 30),
                           ("140", -140, 90), ("KNOTS", -40, 135)]
            new_speeds_data = [("20", 30, 70), ("40", 70, 30), ("60", 70, -25), ("80", 30, -70),
                               ("100", -30, -70), ("120", -65, -25), ("140", -65, 30), ("160", -40, 70)]
            for text, dx, dy in speeds_data:
                self._draw_text(text, dx, dy, self.size[0] * 0.09)
            for text, dx, dy in new_speeds_data:
                self._draw_text(text, dx, dy, self.size[0] * 0.06)
    def _draw_text(self, text, dx, dy, font_size):
        label = CoreLabel(text=text, font_size=font_size)
        label.refresh()
        text_pos = (self.x + dx + self.size[0] / 2 - label.texture.width / 2,
                    self.y + dy + self.size[1] / 2 - label.texture.height / 2)
        self.canvas.add(Rectangle(texture=label.texture, pos=text_pos, size=label.texture.size))
class VSI(Widget):
    def __init__(self, radius, gap, rect_w, offset_y, **kwargs):
        super().__init__(**kwargs)
        self.radius = radius
        self.gap = gap
        self.rect_w = rect_w
        self.offset_y = offset_y
        self.draw_vsi()
        x = 2 * (self.radius + self.gap) + self.rect_w + self.gap - 65
        y = 700 - self.offset_y
        center_x = x + self.radius / 2
        center_y = y + self.radius / 2
        self.animated_arrow = VSIArrow(self.canvas, center_x, center_y, self.radius / 2)
    def draw_vsi(self):
        x = 2 * (self.radius + self.gap) + self.rect_w + self.gap - 65
        y = 700 - self.offset_y
        size = (self.radius, self.radius)
        with self.canvas:
            Color(0, 0, 0, 1)
            Ellipse(pos=(x, y), size=size)
            Color(1, 1, 1, 1)
            text_data = [
                ("INSTANTANEOUS VERTICAL SPEED", 0, 0.23), ("FT/MIN", 0, -0.2), ("X100", 0, -0.245),
                ("10", -0.3, 0.3), ("10", -0.3, -0.3), ("20", 0.3, 0.3), ("20", 0.3, -0.3),
                ("0", -0.45, 0), ("30", 0.45, 0), ("5", -0.4, 0.15), ("25", 0.4, 0.15),
                ("5", -0.4, -0.15), ("25", 0.4, -0.15), ("15", 0, 0.4), ("15", 0, -0.4)
            ]
            for text, dx, dy in text_data:
                self._draw_text(text, x, y, dx, dy, self.radius * 0.05)
    def _draw_text(self, text, x, y, dx, dy, font_size):
        label = CoreLabel(text=text, font_size=font_size)
        label.refresh()
        text_pos = (x + self.radius / 2 + dx * self.radius - label.texture.width / 2,
                    y + self.radius / 2 + dy * self.radius - label.texture.height / 2)
        self.canvas.add(Rectangle(texture=label.texture, pos=text_pos, size=label.texture.size))
class Altimeter(Widget):
    def __init__(self, radius, gap, rect_w, offset_y, **kwargs):
        super().__init__(**kwargs)
        self.radius = radius
        self.gap = gap
        self.rect_w = rect_w
        self.offset_y = offset_y
        self.draw_altimeter()
        x = 2 * (self.radius + self.gap) + self.rect_w + self.gap - 65
        y = 720 - self.radius - self.gap - self.offset_y
        center_x = x + self.radius / 2
        center_y = y + self.radius / 2
        self.animated_arrow = AltimeterArrow(self.canvas, center_x, center_y, self.radius / 2)
    def draw_altimeter(self):
        x = 2 * (self.radius + self.gap) + self.rect_w + self.gap - 65
        y = 720 - self.radius - self.gap - self.offset_y
        size = (self.radius, self.radius)
        with self.canvas:
            Color(0, 0, 0, 1)
            Ellipse(pos=(x, y), size=size)
            Color(1, 1, 1, 1)
            text_data = [
                ("ALT", -0.21, 0.25), ("1000\nFT", 0.35, 0), ("0", 0, 0.4), ("1", 0.19, 0.35), ("2", 0.35, 0.2),
                ("3", 0.35, -0.2), ("4", 0.19, -0.35), ("5", 0, -0.4), ("6", -0.19, -0.35), ("7", -0.35, -0.2),
                ("8", -0.35, 0.2), ("9", -0.19, 0.35), ("///", -0.39, 0)
            ]
            for text, dx, dy in text_data:
                self._draw_text(text, x, y, dx, dy, self.radius * 0.08)
    def _draw_text(self, text, x, y, dx, dy, font_size):
        label = CoreLabel(text=text, font_size=font_size)
        label.refresh()
        text_pos = (x + self.radius / 2 + dx * self.radius - label.texture.width / 2,
                    y + self.radius / 2 + dy * self.radius - label.texture.height / 2)
        self.canvas.add(Rectangle(texture=label.texture, pos=text_pos, size=label.texture.size))
class FlightDisplay(Widget):
    def __init__(self, radius, gap, rect_w, rect_h, offset_y, **kwargs):
        super().__init__(**kwargs)
        self.radius = radius
        self.gap = gap
        self.rect_w = rect_w
        self.rect_h = rect_h
        self.offset_y = offset_y
        self.draw_flight_display()
    def draw_flight_display(self):
        x = 2 * (self.radius + self.gap) - 30
        y = 400 - (self.rect_h // 4) - self.offset_y
        width = self.rect_w + 60
        height = self.rect_h + 200
        with self.canvas:
            Color(0, 0, 0, 1)
            Rectangle(pos=(x, y), size=(width, height))
class MultiFunctionDisplay(Widget):
    def __init__(self, radius, gap, rect_w, rect_h, offset_y, **kwargs):
        super().__init__(**kwargs)
        self.radius = radius
        self.gap = gap
        self.rect_w = rect_w
        self.rect_h = rect_h
        self.offset_y = offset_y
        self.draw_multi_function_display()
    def draw_multi_function_display(self):
        x = self.radius + self.gap
        y = 750 - self.radius - self.gap - self.offset_y - 50
        width = self.rect_w + 70 + 50
        height = self.rect_h // 1.5
        with self.canvas:
            Color(0, 0, 0, 1)
            Rectangle(pos=(x, y), size=(width, height))
            Color(1, 1, 1, 1)
            line_x = x + (3/4) * width
            Line(points=[line_x, y, line_x, y + height], width=1.5)
            line_y = y + (2/3) * height
            Line(points=[line_x, line_y, x, line_y], width=2)
            rect_width = (x + width - 5) - line_x
            rect_height = 10
            total_rect_height = 8 * rect_height
            gap = (height - total_rect_height) / 9
            labels_data = [
                ("O-T", 0.19, -0.019), ("O-P", 0.19, -0.019), ("GPH", 0.19, -0.019), ("USD", 0.19, -0.019),
                ("REM", 0.19, -0.019), ("REQ", 0.19, -0.019), ("DIF", 0.19, -0.019), ("OAT-C", 0.19, -0.019)
            ]
            for i in range(8):
                rect_x = line_x
                rect_y = (y + height - gap) - i * (rect_height + gap)
                Color(0, 1, 0, 1)
                Rectangle(pos=(rect_x + 15, rect_y), size=(rect_width - 30, rect_height))
                Color(1, 1, 1, 1)
                label, dx, dy = labels_data[i]
                font_size = 13
                self._draw_text(label, rect_x + 15, rect_y, dx, dy, font_size)
            Color(1, 1, 1, 1)
            rpm_x = x + 60
            map_x = x + width - 120
            arc_radius = (1/3) * height * 0.5
            arc_center_y = line_y + (y + height - line_y) / 2
            text_y = arc_center_y + arc_radius + 10
            self._draw_text("RPM", rpm_x + 25, text_y - 20, 0, 0, min(width, height) * 0.03)
            self._draw_text("MAP", map_x - 90, text_y - 20, 0, 0, min(width, height) * 0.03)
            Color(0, 1, 0, 1)
            arc_center_x = rpm_x
            Line(
                ellipse=(
                    arc_center_x + 30 - arc_radius, arc_center_y - 30 - arc_radius,
                    arc_radius * 2, arc_radius * 2,
                    -90, 90
                ),
                width=4,
                segments=50
            )
            arc_center_x = map_x
            Line(
                ellipse=(
                    arc_center_x - 90 - arc_radius, arc_center_y - 30 - arc_radius,
                    arc_radius * 2, arc_radius * 2,
                    -90, 90
                ),
                width=4,
                segments=50
            )
            Color(1, 1, 1, 1)
            text_data = [("1   2   3   4   5   6", 0.5, 0.13)]
            for text, dx, dy in text_data:
                self._draw_text(text, x, y, dx, dy, min(width, height) * 0.1)
            Color(1, 0, 0, 1)
            numbers_text = "1   2   3   4   5   6"
            numbers_dx, numbers_dy = 0.5, 0.13
            font_size = min(width, height) * 0.1
            label = CoreLabel(text=numbers_text, font_size=font_size)
            label.refresh()
            numbers_pos_x = x + numbers_dx * self.rect_w - label.texture.width / 2
            numbers_pos_y = y + numbers_dy * self.rect_h - label.texture.height / 2
            char_width = label.texture.width / len(numbers_text)
            start_x = numbers_pos_x
            end_x = numbers_pos_x + label.texture.width
            line_y = numbers_pos_y + label.texture.height / 2 + 100
            Line(points=[start_x, line_y, end_x, line_y], width=1.5)
            Color(1, 1, 1, 1)
            numbers_list = ["1650", "850"]
            list_x = x + 340
            list_y = y + height - 170
            list_font_size = 15
            for num in numbers_list:
                self._draw_text(num, list_x, list_y, 0, 0, list_font_size)
                list_y -= list_font_size + 110
        self.animation = MultiFunctionAnimation(
            self.canvas, x, y, width, height, numbers_pos_x, numbers_pos_y, char_width
        )
    def _draw_text(self, text, x, y, dx, dy, font_size):
        label = CoreLabel(text=text, font_size=font_size)
        label.refresh()
        text_pos = (x + dx * self.rect_w - label.texture.width / 2,
                    y + dy * self.rect_h - label.texture.height / 2)
        rect = Rectangle(texture=label.texture, pos=text_pos, size=label.texture.size)
        self.canvas.add(rect)
        return rect
    def start_animation(self):
        self.animation.start_animation()
    def stop_animation(self):
        self.animation.stop_animation()
class SensorPanel(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.draw_static_elements()
        self.start_stop_button = StartStopButton(
            self.tachometer.animated_arrows,
            self.pressure_gauge.animated_arrow,
            self.simple_gauge.animated_arrow,
            self.vsi.animated_arrow,
            self.altimeter.animated_arrow,
            self.flight_display_circle,
            self.multi_function_display
        )
        self.add_widget(self.start_stop_button)
    def draw_static_elements(self):
        scale = 2
        gap = 60 * scale
        radius = 150 * scale * 1.4
        rect_w, rect_h = 180 * scale, 300 * scale
        offset_y = 150
        with self.canvas:
            Color(0.6, 0.5, 0.6, 1)
            Rectangle(pos=(0, 0), size=(1920, 1080))
            Color(0, 0, 0, 1)
            self.tachometer = Tachometer(self.canvas)
            self.tachometer.draw_tachometer_static(40, 700 - offset_y, radius)
            self.simple_gauge = SimpleGauge(x=radius + gap, y=700 - offset_y, size=radius)
            self.add_widget(self.simple_gauge)
            self.flight_display = FlightDisplay(radius=radius, gap=gap, rect_w=rect_w, rect_h=rect_h, offset_y=offset_y)
            self.add_widget(self.flight_display)
            circle_center_x = 2 * (radius + gap) - 30 + (rect_w + 60) / 2
            circle_center_y = 400 - (rect_h // 4) - offset_y + (rect_h + 200) / 2 + (rect_h + 200) / 4
            circle_radius = ((rect_w + 60) * 0.9) / 2
            self.flight_display_circle = FlightDisplayCircle(self.canvas, circle_center_x, circle_center_y, circle_radius)
            self.vsi = VSI(radius=radius, gap=gap, rect_w=rect_w, offset_y=offset_y)
            self.add_widget(self.vsi)
            self.pressure_gauge = PressureGauge(x=40, y=700 - radius - gap - offset_y, size=radius)
            self.add_widget(self.pressure_gauge)
            self.multi_function_display = MultiFunctionDisplay(radius=radius, gap=gap, rect_w=rect_w, rect_h=rect_h, offset_y=offset_y)
            self.add_widget(self.multi_function_display)
            self.altimeter = Altimeter(radius=radius, gap=gap, rect_w=rect_w, offset_y=offset_y)
            self.add_widget(self.altimeter)
class SensorPanelApp(App):
    def build(self):
        return SensorPanel()
if __name__ == "__main__":
    SensorPanelApp().run()