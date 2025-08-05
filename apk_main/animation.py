from kivy.graphics import Color, Line, Ellipse, PushMatrix, Rotate, PopMatrix, Rectangle, StencilPush, StencilUse, StencilPop, Canvas
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
import math
import random
class AnimatedArrows:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.left_arrow = None
        self.right_arrow = None
        self.current_left_angle = -65
        self.target_left_angle = -65
        self.left_index = 0
        self.engine_rpm_values = []
        self.update_left_event = None
        self.animate_left_event = None
        self.current_right_angle = -65
        self.target_right_angle = -65
        self.right_index = 0
        self.rotor_rpm_values = []
        self.update_right_event = None 
        self.animate_right_event = None 
        self.read_data()
        self.create_arrows()
    def create_arrows(self):
        with self.canvas:
            Color(1, 1, 1, 1)
            self.left_arrow = Line(points=[], width=2)
            self.right_arrow = Line(points=[], width=2)
            self.update_arrows_position(self.left_arrow, -90, self.current_left_angle)
            self.update_arrows_position(self.right_arrow, 90, self.current_right_angle)
    def update_arrows_position(self, arrow, offset_x, angle):
        arrow_length = 80
        x1 = self.center_x + offset_x
        y1 = self.center_y
        if offset_x < 0:
            x2 = x1 + arrow_length * math.cos(math.radians(angle))
            y2 = y1 + arrow_length * math.sin(math.radians(angle))
        else:
            x2 = x1 - arrow_length * math.cos(math.radians(-angle))
            y2 = y1 - arrow_length * math.sin(math.radians(-angle))
        arrow.points = [x1, y1, x2, y2]
    def read_data(self):
        try:
            with open("apk_main\\tachdata.txt", "r") as file:
                for line in file:
                    key, values = line.strip().split(": ")
                    values = [float(v.strip()) for v in values.split(",")]
                    if key == "engine_rpm":
                        self.engine_rpm_values = values
                    elif key == "rotor_rpm":
                        self.rotor_rpm_values = values
                if not self.engine_rpm_values or not self.rotor_rpm_values:
                    raise ValueError("One or both RPM lists are empty")
                print("Loaded engine_rpm.")
                print("Loaded rotor_rpm.")
        except FileNotFoundError:
            print("Error: tachdata.txt not found. Using default data.")
            self.engine_rpm_values = [800, 900, 1000, 900]
            self.rotor_rpm_values = [600, 700, 800, 700]
        except ValueError as e:
            print(f"Error: Invalid data format in tachdata.txt. Using default data.")
            self.engine_rpm_values = [800, 900, 1000, 900]
            self.rotor_rpm_values = [600, 700, 800, 700]
    def animate_left_arrow(self, dt):
        if self.engine_rpm_values:
            left_length = len(self.engine_rpm_values)
            engine_rpm = self.engine_rpm_values[self.left_index]
            self.target_left_angle = self.rpm_to_angle(engine_rpm, is_right_arrow=False)
            self.left_index = (self.left_index + 1) % left_length
    def animate_right_arrow(self, dt):
        if self.rotor_rpm_values:
            right_length = len(self.rotor_rpm_values)
            rotor_rpm = self.rotor_rpm_values[self.right_index]
            self.target_right_angle = self.rpm_to_angle(rotor_rpm, is_right_arrow=True)
            self.right_index = (self.right_index + 1) % right_length
    def update_left_arrow_step(self, dt):
        easing_factor = 0.1
        diff_left = self.target_left_angle - self.current_left_angle
        self.current_left_angle += diff_left * easing_factor * (dt * 60)
        self.update_arrows_position(self.left_arrow, -90, self.current_left_angle)
    def update_right_arrow_step(self, dt):
        easing_factor = 0.1
        diff_right = self.target_right_angle - self.current_right_angle
        self.current_right_angle += diff_right * easing_factor * (dt * 60)
        self.update_arrows_position(self.right_arrow, 90, self.current_right_angle)
    def rpm_to_angle(self, rpm, is_right_arrow=False):
        rpm_map = {
            500: -65, 530: -58, 560: -51, 590: -46 if not is_right_arrow else -47,
            600: -45, 630: -40, 660: -35, 690: -33, 700: -30, 730: -20,
            760: -10, 790: -6, 800: 0, 830: 10, 860: 20, 890: 26,
            900: 30, 930: 35, 960: 40, 990: 42, 1000: 45, 1030: 52,
            1060: 59, 1090: 62, 1100: 65
        }
        return rpm_map.get(rpm, 0)
    def start_animation(self):
        if self.update_left_event is None or not self.update_left_event.is_triggered:
            self.update_left_event = Clock.schedule_interval(self.update_left_arrow_step, 1 / 60)
        if self.animate_left_event is None or not self.animate_left_event.is_triggered:
            self.animate_left_event = Clock.schedule_interval(self.animate_left_arrow, 1)  # 1 раз в секунду
        if self.update_right_event is None or not self.update_right_event.is_triggered:
            self.update_right_event = Clock.schedule_interval(self.update_right_arrow_step, 1 / 60)
        if self.animate_right_event is None or not self.animate_right_event.is_triggered:
            self.animate_right_event = Clock.schedule_interval(self.animate_right_arrow, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_left_event is not None and self.update_left_event.is_triggered:
            self.update_left_event.cancel()
        if self.animate_left_event is not None and self.animate_left_event.is_triggered:
            self.animate_left_event.cancel()
        if self.update_right_event is not None and self.update_right_event.is_triggered:
            self.update_right_event.cancel()
        if self.animate_right_event is not None and self.animate_right_event.is_triggered:
            self.animate_right_event.cancel()
class PressureGaugeArrow:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.arrow = None
        self.current_angle = 50
        self.target_angle = 50
        self.pressure_values = []
        self.pressure_index = 0
        self.update_event = None
        self.animate_event = None
        self.read_data()
        self.create_arrow()
    def create_arrow(self):
        with self.canvas:
            Color(1, 1, 1, 1)
            arrow_length = self.radius * 0.8
            self.arrow = Line(points=[], width=2)
            self.update_arrow_position(self.current_angle)
    def update_arrow_position(self, angle):
        arrow_length = self.radius * 0.8
        x1 = self.center_x
        y1 = self.center_y
        angle_rad = math.radians(angle)
        x2 = x1 + arrow_length * math.cos(angle_rad)
        y2 = y1 + arrow_length * math.sin(angle_rad)
        self.arrow.points = [x1, y1, x2, y2]
    def read_data(self):
        try:
            with open("apk_main\\pressdata.txt", "r") as file:
                for line in file:
                    key, values = line.strip().split(": ")
                    if key == "pressure":
                        self.pressure_values = [float(v.strip()) for v in values.split(",")]
                if not self.pressure_values:
                    raise ValueError("Pressure list is empty")
                print("Loaded pressure.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading pressdata.txt. Using default data.")
            self.pressure_values = [15, 16]
    def animate_arrow(self, dt):
        if self.pressure_values:
            pressure_length = len(self.pressure_values)
            pressure = self.pressure_values[self.pressure_index]
            self.target_angle = self.pressure_to_angle(pressure)
            self.pressure_index = (self.pressure_index + 1) % pressure_length
    def update_arrow_step(self, dt):
        easing_factor = 0.1
        diff = self.target_angle - self.current_angle
        self.current_angle += diff * easing_factor * (dt * 60)
        self.update_arrow_position(self.current_angle)
    def pressure_to_angle(self, pressure):
        pressure_to_angle_map = {15: 130, 15.2: 129, 15.4: 128, 15.6: 127, 15.8: 126, 16: 125, 16.2: 124, 16.4: 123, 16.6: 122, 
                                 16.8: 121, 17: 120, 17.2: 119, 17.4: 118, 17.6: 117, 17.8: 116, 18: 115, 18.2: 114, 18.4: 113, 
                                 18.6: 112, 18.8: 111, 19: 110, 19.2: 109, 19.4: 108, 19.6: 107, 19.8: 106, 20: 105, 20.2: 104, 
                                 20.4: 103, 20.6: 102, 20.8: 101, 21: 100, 21.1: 99, 21.2: 98, 21.3: 97, 21.4: 96, 21.5: 95, 
                                 21.6: 94, 21.7: 93, 21.8: 92, 21.9: 91, 22: 90, 22.1: 89, 22.2: 88, 22.3: 87, 22.4: 86, 
                                 22.5: 85, 22.6: 84, 22.7: 83, 22.8: 82, 22.9: 81, 23: 80}
        return pressure_to_angle_map.get(pressure, 90)
    def start_animation(self):
        if self.update_event is None or not self.update_event.is_triggered:
            self.update_event = Clock.schedule_interval(self.update_arrow_step, 1 / 60)
        if self.animate_event is None or not self.animate_event.is_triggered:
            self.animate_event = Clock.schedule_interval(self.animate_arrow, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_event is not None and self.update_event.is_triggered:
            self.update_event.cancel()
        if self.animate_event is not None and self.animate_event.is_triggered:
            self.animate_event.cancel()
class SimpleGaugeArrow:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.arrow = None
        self.current_angle = 90
        self.target_angle = 90
        self.knots_values = []
        self.knots_index = 0
        self.update_event = None
        self.animate_event = None
        self.read_data()
        self.create_arrow()
    def create_arrow(self):
        with self.canvas:
            Color(1, 1, 1, 1)
            arrow_length = self.radius * 0.8
            self.arrow = Line(points=[], width=2)
            self.update_arrow_position(self.current_angle)
    def update_arrow_position(self, angle):
        arrow_length = self.radius * 0.8
        x1 = self.center_x
        y1 = self.center_y
        angle_rad = math.radians(angle)
        x2 = x1 + arrow_length * math.cos(angle_rad)
        y2 = y1 + arrow_length * math.sin(angle_rad)
        self.arrow.points = [x1, y1, x2, y2]
    def read_data(self):
        try:
            with open("apk_main\\knotsdata.txt", "r") as file:
                for line in file:
                    key, values = line.strip().split(": ")
                    if key == "knots":
                        self.knots_values = [float(v.strip()) for v in values.split(",")]
                if not self.knots_values:
                    raise ValueError("Knots list is empty")
                print("Loaded knots.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading knotsdata.txt. Using default data.")
            self.knots_values = [20, 30, 40, 50]
    def animate_arrow(self, dt):
        if self.knots_values:
            knots_length = len(self.knots_values)
            knots = self.knots_values[self.knots_index]
            self.target_angle = self.knots_to_angle(knots)
            self.knots_index = (self.knots_index + 1) % knots_length
    def update_arrow_step(self, dt):
        easing_factor = 0.1
        diff = self.target_angle - self.current_angle
        self.current_angle += diff * easing_factor * (dt * 60)
        self.update_arrow_position(self.current_angle)
    def knots_to_angle(self, knots):
        knots_to_angle_map = {20: 70, 21: 67.5, 22: 65, 23: 62.5, 24: 60, 25: 57.5, 26: 55, 27: 52.5, 28: 50, 29: 47.5, 
                              30: 45, 31: 42, 32: 39, 33: 36, 34: 33, 35: 30, 36: 27, 37: 24, 38: 21, 39: 18, 40: 15, 
                              41: 12, 42: 9, 43: 6, 44: 3, 45: 0, 46: -3, 47: -6, 48: -9, 49: -12, 50: -15, 51: -17.5, 
                              52: -20, 53: -22.5, 54: -25, 55: -27.5, 56: -30, 57: -32.5, 58: -35, 59: -37.5, 60: -40, 
                              61: -43, 62: -46, 63: -49, 64: -52, 65: -55, 66: -58, 67: -61, 68: -64, 69: -67, 70: -70, 
                              71: -71.7, 72: -73.4, 73: -75.1, 74: -76.8, 75: -78.5, 76: -80.2, 77: -81.9, 78: -83.6, 
                              79: -85.3, 80: -87, 81: -89.3, 82: -91.6, 83: -93.9, 84: -96.2, 85: -98.5, 86: -100.8, 
                              87: -103.1, 88: -105.4, 89: -107.7, 90: -110, 91: -112, 92: -114, 93: -116, 94: -118, 
                              95: -120, 96: -122, 97: -124, 98: -126, 99: -128, 100: -130, 101: -132, 102: -134, 
                              103: -136, 104: -138, 105: -140, 106: -142, 107: -144, 108: -146, 109: -148, 110: -150, 
                              111: -152, 112: -154, 113: -156, 114: -158, 115: -160, 116: -162, 117: -164, 118: -166, 119: -168, 120: -170}
        return knots_to_angle_map.get(knots, 80)
    def start_animation(self):
        if self.update_event is None or not self.update_event.is_triggered:
            self.update_event = Clock.schedule_interval(self.update_arrow_step, 1 / 60)
        if self.animate_event is None or not self.animate_event.is_triggered:
            self.animate_event = Clock.schedule_interval(self.animate_arrow, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_event is not None and self.update_event.is_triggered:
            self.update_event.cancel()
        if self.animate_event is not None and self.animate_event.is_triggered:
            self.animate_event.cancel()
class VSIArrow:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.arrow = None
        self.current_angle = 180
        self.target_angle = 180 
        self.vs_values = []
        self.vs_index = 0
        self.update_event = None
        self.animate_event = None
        self.read_data()
        self.create_arrow()
    def create_arrow(self):
        with self.canvas:
            Color(1, 1, 1, 1)
            arrow_length = self.radius * 0.8
            self.arrow = Line(points=[], width=2)
            self.update_arrow_position(self.current_angle)
    def update_arrow_position(self, angle):
        arrow_length = self.radius * 0.8
        x1 = self.center_x
        y1 = self.center_y
        angle_rad = math.radians(angle)
        x2 = x1 + arrow_length * math.cos(angle_rad)
        y2 = y1 + arrow_length * math.sin(angle_rad)
        self.arrow.points = [x1, y1, x2, y2]
    def read_data(self):
        try:
            with open("apk_main\\VSdata.txt", "r") as file:
                for line in file:
                    key, values = line.strip().split(": ")
                    if key == "vertical_speed":
                        self.vs_values = [float(v.strip()) for v in values.split(",")]
                if not self.vs_values:
                    raise ValueError("Vertical speed list is empty")
                print("Loaded vertical speed.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading VSdata.txt. Using default data.")
            self.vs_values = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1, 1, 0, -1, -2, -3, -3, -2, -4, -4, -3, -2, -1, 0]
    def animate_arrow(self, dt):
        if self.vs_values:
            vs_length = len(self.vs_values)
            vs = self.vs_values[self.vs_index]
            self.target_angle = self.vs_to_angle(vs)
            self.vs_index = (self.vs_index + 1) % vs_length
    def update_arrow_step(self, dt):
        easing_factor = 0.1
        diff = self.target_angle - self.current_angle
        self.current_angle += diff * easing_factor * (dt * 60)
        self.update_arrow_position(self.current_angle)
    def vs_to_angle(self, vs):
        vs_to_angle_map = {0: 180, 0.2: 179, 0.4: 178, 0.6: 177, 0.8: 176, 1: 175, 1.2: 174, 1.4: 173, 1.6: 172, 
                           1.8: 171, 2: 170, 2.2: 169, 2.4: 168, 2.6: 167, 2.8: 166, 3: 165, 3.3: 164.5, 3.6: 164.1, 
                           3.7: 164, 3.9: 163.5, 4: 163, 4.3: 162, 4.6: 161, 4.9: 160.5, 5: 160, -0.2: 181, -0.4: 182, 
                           -0.6: 183, -0.8: 184, -1: 185, -1.2: 186, -1.4: 187, -1.6: 188, -1.8: 189, -2: 190, -2.3: 190.5, 
                           -2.6: 191, -2.9: 191.5, -3: 192, -3.3: 193, -3.6: 193.5, -3.9: 194.5, -4: 195, -4.2: 196, -4.4: 197, 
                           -4.6: 198, -4.8: 199, -5: 200}
        return vs_to_angle_map.get(vs, 180)
    def start_animation(self):
        if self.update_event is None or not self.update_event.is_triggered:
            self.update_event = Clock.schedule_interval(self.update_arrow_step, 1 / 60)
        if self.animate_event is None or not self.animate_event.is_triggered:
            self.animate_event = Clock.schedule_interval(self.animate_arrow, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_event is not None and self.update_event.is_triggered:
            self.update_event.cancel()
        if self.animate_event is not None and self.animate_event.is_triggered:
            self.animate_event.cancel()
class AltimeterArrow:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.arrow = None
        self.current_angle = 270
        self.target_angle = 270
        self.alt_values = []
        self.alt_index = 0
        self.update_event = None
        self.animate_event = None
        self.read_data()
        self.create_arrow()
    def create_arrow(self):
        with self.canvas:
            Color(1, 1, 1, 1)
            arrow_length = self.radius * 0.8
            self.arrow = Line(points=[], width=2)
            self.update_arrow_position(self.current_angle)
    def update_arrow_position(self, angle):
        arrow_length = self.radius * 0.8
        x1 = self.center_x
        y1 = self.center_y
        angle_rad = math.radians(angle)
        x2 = x1 + arrow_length * math.cos(angle_rad)
        y2 = y1 + arrow_length * math.sin(angle_rad)
        self.arrow.points = [x1, y1, x2, y2]
    def read_data(self):
        try:
            with open("apk_main\\altdata.txt", "r") as file:
                for line in file:
                    key, values = line.strip().split(": ")
                    if key == "altitude":
                        self.alt_values = [float(v.strip()) for v in values.split(",")]
                if not self.alt_values:
                    raise ValueError("Altitude list is empty")
                print("Loaded altitude.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading altdata.txt. Using default data.")
            self.alt_values = [0, 1, 2, 3, 4, 5, 6, 7, 7, 6, 7, 6, 7, 6, 7, 6, 7, 7, 7, 7, 7, 7, 7, 6, 5, 4, 3, 2, 1, 0, 0, 0, 0, 0]
    def animate_arrow(self, dt):
        if self.alt_values:
            alt_length = len(self.alt_values)
            alt = self.alt_values[self.alt_index]
            self.target_angle = self.alt_to_angle(alt)
            self.alt_index = (self.alt_index + 1) % alt_length
    def update_arrow_step(self, dt):
        easing_factor = 0.1
        diff = self.target_angle - self.current_angle
        self.current_angle += diff * easing_factor * (dt * 60)
        self.update_arrow_position(self.current_angle)
    def alt_to_angle(self, alt):
        alt_to_angle_map = {0: 90, 0.1: 87.5, 0.2: 85, 0.3: 82.5, 0.4: 80, 0.5: 77.5, 0.6: 75, 0.7: 72.5, 0.8: 70, 
                            0.9: 67.5, 1: 65, 1.2: 57, 1.4: 49, 1.6: 41, 1.8: 33, 2: 28, 2.2: 17, 2.4: 6, 2.6: -5, 
                            2.8: -16, 3: -27, 3.1: -27, 3.2: -30.8, 3.3: -34.6, 3.4: -38.4, 3.5: -42.2, 3.6: -46, 
                            3.7: -49.8, 3.8: -53.6, 3.9: -57.4, 4: -65, 4.1: -65, 4.2: -67.5, 4.3: -70, 4.4: -72.5, 
                            4.5: -75, 4.6: -77.5, 4.7: -80, 4.8: -82.5, 4.9: -85, 4.92: -86, 4.94: -87, 4.96: -88, 
                            4.98: -89, 5: -90, 5.032258: -91, 5.064516: -92, 5.096774: -93, 5.129032: -94, 5.161290: -95, 
                            5.193548: -96, 5.225806: -97, 5.258065: -98, 5.290323: -99, 5.322581: -100, 5.354839: -101, 
                            5.387097: -102, 5.419355: -103, 5.451613: -104, 5.483871: -105, 5.516129: -106, 5.548387: -107, 
                            5.580645: -108, 5.612903: -109, 5.645161: -110, 5.677419: -111, 5.709677: -112, 5.741935: -113, 
                            5.774194: -114, 5.806452: -115, 5.838710: -116, 5.870968: -117, 5.903226: -118, 5.935484: -119, 
                            6.032258: -120, 6.064516: -121, 6.096774: -122, 6.129032: -123, 6.161290: -124, 6.193548: -125, 
                            6.225806: -126, 6.258065: -127, 6.290323: -128, 6.322581: -129, 6.354839: -130, 6.387097: -131, 
                            6.419355: -132, 6.451613: -133, 6.483871: -134, 6.516129: -135, 6.548387: -136, 6.580645: -137, 
                            6.612903: -138, 6.645161: -139, 6.677419: -140, 6.709677: -141, 6.741935: -142, 6.774194: -143, 
                            6.806452: -144, 6.838710: -145, 6.870968: -146, 6.903226: -147, 6.935484: -148, 6.967742: -149, 7.000000: -150}
        return alt_to_angle_map.get(alt, 90)
    def start_animation(self):
        if self.update_event is None or not self.update_event.is_triggered:
            self.update_event = Clock.schedule_interval(self.update_arrow_step, 1 / 60)
        if self.animate_event is None or not self.animate_event.is_triggered:
            self.animate_event = Clock.schedule_interval(self.animate_arrow, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_event is not None and self.update_event.is_triggered:
            self.update_event.cancel()
        if self.animate_event is not None and self.animate_event.is_triggered:
            self.animate_event.cancel()
class FlightDisplayCircle:
    def __init__(self, canvas, center_x, center_y, radius):
        self.canvas = canvas
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.current_angle = 0
        self.target_angle = 0
        self.angle_values = []
        self.angle_index = 0
        self.blue_proportion = 0.5  
        self.yellow_proportion = 0.5
        self.proportion_values = []
        self.proportion_index = 0
        self.angle_to_rotation_map = {}
        for angle in range(-50, 51):
            self.angle_to_rotation_map[angle] = float(angle)
        self.update_event = None
        self.animate_event = None
        self.compass_center_x = self.center_x
        self.compass_center_y = self.center_y - self.radius - 210
        self.compass_current_angle = 0
        self.compass_target_angle = 0
        self.compass_angle_values = []
        self.compass_angle_index = 0
        self.compass_update_event = None
        self.compass_animate_event = None
        self.compass_canvas = Canvas()
        self.canvas.add(self.compass_canvas)
        self.blue_ellipse = None
        self.yellow_ellipse = None
        self.left_line = None
        self.right_line = None
        self.upper_line = None
        self.third_line = None
        self.fourth_line = None
        self.lower_upper_line = None
        self.lower_third_line = None
        self.lower_fourth_line = None
        self.tick_marks = []
        self.compass_triangle_lines = []
        self.read_data()
        self.create_circle()
    def angle_to_rotation(self, angle):
        return self.angle_to_rotation_map.get(angle, 0.0)
    def _draw_text(self, text, x, y, font_size):
        label = CoreLabel(text=text, font_size=font_size, color=(1, 1, 1, 1))
        label.refresh()
        text_pos = (x - label.texture.width / 2, y - label.texture.height / 2)
        rect = Rectangle(texture=label.texture, size=label.texture.size, pos=text_pos)
        self.compass_canvas.add(rect)
        return rect
    def create_circle(self):
        if self.blue_ellipse and self.yellow_ellipse:
            self.canvas.remove(self.blue_ellipse)
            self.canvas.remove(self.yellow_ellipse)
        if self.left_line and self.right_line:
            self.canvas.remove(self.left_line)
            self.canvas.remove(self.right_line)
        if self.upper_line:
            self.canvas.remove(self.upper_line)
        if self.third_line:
            self.canvas.remove(self.third_line)
        if self.fourth_line:
            self.canvas.remove(self.fourth_line)
        if self.lower_upper_line:
            self.canvas.remove(self.lower_upper_line)
        if self.lower_third_line:
            self.canvas.remove(self.lower_third_line)
        if self.lower_fourth_line:
            self.canvas.remove(self.lower_fourth_line)
        for tick in self.tick_marks:
            self.canvas.remove(tick)
        self.tick_marks = []
        self.compass_canvas.clear()
        self.compass_triangle_lines = []
        with self.canvas:
            PushMatrix()
            Rotate(angle=-self.current_angle, origin=(self.center_x, self.center_y))
            Color(0, 0, 1, 1)
            self.blue_ellipse = Ellipse(
                pos=(self.center_x - self.radius, self.center_y - self.radius),
                size=(self.radius * 2, self.radius * 2)
            )
            horizon_y = self.center_y + self.radius - (self.blue_proportion * 2 * self.radius)
            StencilPush()
            Rectangle(
                pos=(self.center_x - self.radius, self.center_y - self.radius),
                size=(self.radius * 2, (self.center_y + self.radius) - horizon_y)
            )
            StencilUse()
            Color(1, 0.5, 0, 1)
            self.yellow_ellipse = Ellipse(
                pos=(self.center_x - self.radius, self.center_y - self.radius),
                size=(self.radius * 2, self.radius * 2)
            )
            StencilPop()
            PopMatrix()
            Color(1, 1, 1, 1)
            left_line_x_start = self.center_x - 46
            left_line_x_end = left_line_x_start + 100
            left_line_y = self.center_y
            self.left_line = Line(points=[left_line_x_start, left_line_y, left_line_x_end, left_line_y], width=5)
            upper_line_x_start = self.center_x - 30 
            upper_line_length = 100 / 1.5
            upper_line_x_end = upper_line_x_start + upper_line_length
            upper_line_y = self.center_y + 30
            self.upper_line = Line(points=[upper_line_x_start, upper_line_y, upper_line_x_end, upper_line_y], width=3)
            third_line_x_start = self.center_x - 10 
            third_line_length = upper_line_length / 3
            third_line_x_end = third_line_x_start + third_line_length
            third_line_y = upper_line_y + 30
            self.third_line = Line(points=[third_line_x_start, third_line_y, third_line_x_end, third_line_y], width=2)
            fourth_line_x_start = self.center_x - 46
            fourth_line_length = 100 
            fourth_line_x_end = fourth_line_x_start + fourth_line_length
            fourth_line_y = third_line_y + 30
            self.fourth_line = Line(points=[fourth_line_x_start, fourth_line_y, fourth_line_x_end, fourth_line_y], width=3)
            lower_upper_line_x_start = self.center_x - 30 
            lower_upper_line_length = 100 / 1.5 
            lower_upper_line_x_end = lower_upper_line_x_start + lower_upper_line_length
            lower_upper_line_y = self.center_y - 30  
            self.lower_upper_line = Line(points=[lower_upper_line_x_start, lower_upper_line_y, lower_upper_line_x_end, lower_upper_line_y], width=3)
            lower_third_line_x_start = self.center_x - 10  
            lower_third_line_length = upper_line_length / 3
            lower_third_line_x_end = lower_third_line_x_start + lower_third_line_length
            lower_third_line_y = self.center_y - 60
            self.lower_third_line = Line(points=[lower_third_line_x_start, lower_third_line_y, lower_third_line_x_end, lower_third_line_y], width=2)
            lower_fourth_line_x_start = self.center_x - 46 
            lower_fourth_line_length = 100 
            lower_fourth_line_x_end = lower_fourth_line_x_start + lower_fourth_line_length
            lower_fourth_line_y = self.center_y - 90 
            self.lower_fourth_line = Line(points=[lower_fourth_line_x_start, lower_fourth_line_y, lower_fourth_line_x_end, lower_fourth_line_y], width=3)
            scale_radius = self.radius * 0.95 
            major_tick_length = 10 
            minor_tick_length = 5 
            for angle in range(20, 160, 5):
                angle_rad = math.radians(angle)
                start_x = self.center_x + scale_radius * math.cos(angle_rad)
                start_y = self.center_y + scale_radius * math.sin(angle_rad)
                if angle % 10 == 0:
                    end_x = self.center_x + (scale_radius - major_tick_length) * math.cos(angle_rad)
                    end_y = self.center_y + (scale_radius - major_tick_length) * math.sin(angle_rad)
                    self.tick_marks.append(Line(points=[start_x, start_y, end_x, end_y], width=2))
                else:  
                    end_x = self.center_x + (scale_radius - minor_tick_length) * math.cos(angle_rad)
                    end_y = self.center_y + (scale_radius - minor_tick_length) * math.sin(angle_rad)
                    self.tick_marks.append(Line(points=[start_x, start_y, end_x, end_y], width=1))
        with self.compass_canvas:
            Color(1, 1, 1, 1) 
            dash_length = 10
            PushMatrix()
            Rotate(angle=self.compass_current_angle, origin=(self.compass_center_x, self.compass_center_y))
            for angle in range(0, 360, 5):
                angle_rad = math.radians(angle)
                start_x = self.compass_center_x + self.radius * math.cos(angle_rad)
                start_y = self.compass_center_y + self.radius * math.sin(angle_rad)
                end_x = self.compass_center_x + (self.radius - dash_length) * math.cos(angle_rad)
                end_y = self.compass_center_y + (self.radius - dash_length) * math.sin(angle_rad)
                self.compass_canvas.add(Line(points=[start_x, start_y, end_x, end_y], width=2))
            text_radius = self.radius - 25 
            font_size = self.radius * 0.1 
            compass_labels = [
                ("N", 0), 
                ("E", 90),  
                ("S", 180),  
                ("W", 270)  
            ]
            for text, angle in compass_labels:
                angle_rad = math.radians(angle)
                pos_x = self.compass_center_x + text_radius * math.cos(angle_rad)
                pos_y = self.compass_center_y + text_radius * math.sin(angle_rad)
                self._draw_text(text, pos_x, pos_y, font_size)
            PopMatrix()
            triangle_height = self.radius * 0.3
            triangle_base = self.radius * 0.3
            top_x = self.compass_center_x
            top_y = self.compass_center_y + triangle_height
            left_x = self.compass_center_x - triangle_base / 2
            left_y = self.compass_center_y - triangle_height / 2
            right_x = self.compass_center_x + triangle_base / 2
            right_y = self.compass_center_y - triangle_height / 2
            mid_x = self.compass_center_x
            mid_y = self.compass_center_y
            self.compass_triangle_lines.append(Line(points=[top_x, top_y, left_x, left_y], width=2))  
            self.compass_triangle_lines.append(Line(points=[top_x, top_y, right_x, right_y], width=2))  
            self.compass_triangle_lines.append(Line(points=[left_x, left_y, right_x, right_y], width=2))  
            self.compass_triangle_lines.append(Line(points=[left_x, left_y, mid_x, mid_y], width=2))  
            self.compass_triangle_lines.append(Line(points=[right_x, right_y, mid_x, mid_y], width=2))
    def read_data(self):
        try:
            with open("apk_main\\horizontdata.txt", "r", newline='') as file:
                for line in file:
                    line = line.replace('\r', '').replace('\n', '').strip()
                    if not line:
                        continue
                    if ": " not in line:
                        continue
                    key, values = line.split(": ")
                    if key == "angle":
                        self.angle_values = [float(v.strip()) for v in values.split(",")]
                    elif key == "proportion":
                        proportions = []
                        for v in values.split(","):
                            v = v.strip()
                            proportion = float(v)
                            proportions.append(proportion)
                        self.proportion_values = proportions
                if not self.angle_values:
                    raise ValueError("Angle list is empty")
                if not self.proportion_values:
                    raise ValueError("Proportion list is empty")
                print("Loaded angles.")
                print("Loaded proportions.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading horizontdata.txt. Using default data.")
            self.angle_values = [0, 45, 90, 135]
            self.proportion_values = [0.5, 0.6, 0.7, 0.4]
        try:
            with open("apk_main\\kompasdata.txt", "r") as file:
                for line in file:
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith("angle:"):
                        values_part = line[len("angle:"):].strip()
                        values = [float(v.strip()) for v in values_part.split(",")]
                        self.compass_angle_values = values
                        break
                if not self.compass_angle_values:
                    raise ValueError("Compass angle list is empty")
                print("Loaded compass angles.")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading kompasdata.txt: {e}. Using default data.")
            self.compass_angle_values = [1, 45, 90, 135, -90, -45]
    def animate_circle(self, dt):
        if self.angle_values and self.proportion_values:
            angle_length = len(self.angle_values)
            proportion_length = len(self.proportion_values)
            raw_angle = self.angle_values[self.angle_index]
            self.target_angle = self.angle_to_rotation(raw_angle)
            self.blue_proportion = self.proportion_values[self.proportion_index]
            self.yellow_proportion = 1.0 - self.blue_proportion
            self.angle_index = (self.angle_index + 1) % angle_length
            self.proportion_index = (self.proportion_index + 1) % proportion_length
    def update_circle_step(self, dt):
        easing_factor = 0.1
        diff = self.target_angle - self.current_angle
        self.current_angle += diff * easing_factor * (dt * 60)
        self.create_circle()
    def animate_compass(self, dt):
        if self.compass_angle_values:
            angle_length = len(self.compass_angle_values)
            self.compass_target_angle = self.compass_angle_values[self.compass_angle_index]
            self.compass_angle_index = (self.compass_angle_index + 1) % angle_length  
    def update_compass_step(self, dt):
        easing_factor = 0.1
        diff = self.compass_target_angle - self.compass_current_angle
        self.compass_current_angle += diff * easing_factor * (dt * 60)
        self.create_circle()
    def start_animation(self):
        if self.update_event is None or not self.update_event.is_triggered:
            self.update_event = Clock.schedule_interval(self.update_circle_step, 1 / 60)
        if self.animate_event is None or not self.animate_event.is_triggered:
            self.animate_event = Clock.schedule_interval(self.animate_circle, 1)  # 1 раз в секунду
        if self.compass_update_event is None or not self.compass_update_event.is_triggered:
            self.compass_update_event = Clock.schedule_interval(self.update_compass_step, 1 / 60)
        if self.compass_animate_event is None or not self.compass_animate_event.is_triggered:
            self.compass_animate_event = Clock.schedule_interval(self.animate_compass, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.update_event is not None and self.update_event.is_triggered:
            self.update_event.cancel()
        if self.animate_event is not None and self.animate_event.is_triggered:
            self.animate_event.cancel()
        if self.compass_update_event is not None and self.compass_update_event.is_triggered:
            self.compass_update_event.cancel()
        if self.compass_animate_event is not None and self.compass_animate_event.is_triggered:
            self.compass_animate_event.cancel()
class MultiFunctionAnimation:
    def __init__(self, canvas, x, y, width, height, numbers_pos_x, numbers_pos_y, char_width):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.numbers_pos_x = numbers_pos_x
        self.numbers_pos_y = numbers_pos_y
        self.char_width = char_width
        self.fill_numbers = []  
        self.rpm_map_numbers = []  
        self.column_blocks = []  
        self.label_numbers = []  
        self.column_positions = {}
        self.column_ranges = {
            1: 3,  
            2: 2,  
            3: 1,  
            4: 2,  
            5: 3,  
            6: 1   
        }
        self.column_base_height = 5  
        self.block_height = 5 * 3 
        self.block_width = 10 * 1.8
        for i in range(1, 7):
            column_x = self.numbers_pos_x + (i * 2 - 1) * (self.char_width  / 2) + (i - 1) * 40
            self.column_positions[i] = (column_x, self.numbers_pos_y)
        self.animation_event = None
        self.draw_static_elements()
    def _draw_text(self, text, x, y, font_size):
        label = CoreLabel(text=text, font_size=font_size, color=(1, 1, 1, 1))
        label.refresh()
        text_pos = (x - label.texture.width / 2, y - label.texture.height / 2)
        rect = Rectangle(texture=label.texture, size=label.texture.size, pos=text_pos)
        self.canvas.add(rect)
        return rect
    def draw_static_elements(self):
        rpm_x = self.x + 60
        map_x = self.x + self.width - 120
        arc_radius = (1/3) * self.height * 0.5
        arc_center_y = (self.y + (2/3) * self.height) + (self.y + self.height - (self.y + (2/3) * self.height)) / 2
        text_y = arc_center_y + arc_radius + 10
        rpm_value = random.randint(2300, 2500) 
        map_value = random.uniform(23.0, 27.0)
        self.rpm_map_numbers.append(self._draw_text(f"{rpm_value:.0f}", rpm_x + 25, text_y - 40 - 40, min(self.width, self.height) * 0.1)) 
        self.rpm_map_numbers.append(self._draw_text(f"{map_value:.1f}", map_x - 90, text_y - 40 - 40, min(self.width, self.height) * 0.1))
    def update_animation(self, dt):
        for fill_num in self.fill_numbers:
            self.canvas.remove(fill_num)
        for block in self.column_blocks:
            self.canvas.remove(block)
        for label_num in self.label_numbers:
            self.canvas.remove(label_num)
        for rpm_map_num in self.rpm_map_numbers:
            self.canvas.remove(rpm_map_num)
        self.fill_numbers = []
        self.column_blocks = []
        self.label_numbers = []
        self.rpm_map_numbers = []
        fill_x = self.x + self.width / 2
        fill_y = self.y + self.height * 0.06
        fill_1 = random.randint(1450, 1550) 
        fill_2 = random.randint(5, 15)      
        self.fill_numbers.append(self._draw_text(str(fill_1), fill_x - 40 - 10, fill_y, min(self.width, self.height) * 0.1))  
        self.fill_numbers.append(self._draw_text(str(fill_2), fill_x + 40 - 10, fill_y, min(self.width, self.height) * 0.1)) 
        Color(0, 0, 1, 1)  
        for i in range(1, 7):
            column_x, column_y = self.column_positions[i]
            column_y += 40
            range_blocks = self.column_ranges[i]
            num_blocks = self.column_base_height + random.randint(-range_blocks, range_blocks)
            num_blocks = max(0, num_blocks)  
            for j in range(num_blocks):
                block_y = column_y + j * self.block_height
                block = Rectangle(
                    pos=(column_x - self.block_width / 2, block_y),
                    size=(self.block_width, self.block_height)
                )
                self.canvas.add(block)
                self.column_blocks.append(block)
        Color(1, 1, 1, 1)
        line_x = self.x + (3/4) * self.width
        rect_width = (self.x + self.width - 5) - line_x
        rect_height = 10
        total_rect_height = 8 * rect_height
        gap = (self.height - total_rect_height) / 9
        ranges = {
            0: (200, 10), 
            1: (50, 10),   
            2: (10, 5),    
            3: (60, 5),    
            4: (40, 5),    
            5: (20, 5),    
            6: (80, 10),   
            7: (20, 5)    
        }
        for i in range(8):
            rect_x = line_x
            rect_y = (self.y + self.height - gap) - i * (rect_height + gap)
            base_value, range_value = ranges[i]
            value = random.randint(base_value - range_value, base_value + range_value)
            num_rect = self._draw_text(str(value), rect_x - 20 + 55, rect_y - 12, 13) 
            self.label_numbers.append(num_rect)
        rpm_x = self.x + 60
        map_x = self.x + self.width - 120
        arc_radius = (1/3) * self.height * 0.5
        arc_center_y = (self.y + (2/3) * self.height) + (self.y + self.height - (self.y + (2/3) * self.height)) / 2
        text_y = arc_center_y + arc_radius + 10
        rpm_value = random.randint(2300, 2500)  
        map_value = random.uniform(23.0, 27.0)  
        self.rpm_map_numbers.append(self._draw_text(f"{rpm_value:.0f}", rpm_x + 25, text_y - 40 - 40, min(self.width, self.height) * 0.1))  
        self.rpm_map_numbers.append(self._draw_text(f"{map_value:.1f}", map_x - 90, text_y - 40 - 40, min(self.width, self.height) * 0.1))  
    def start_animation(self):
        if self.animation_event is None or not self.animation_event.is_triggered:
            self.animation_event = Clock.schedule_interval(self.update_animation, 1)  # 1 раз в секунду
    def stop_animation(self):
        if self.animation_event is not None and self.animation_event.is_triggered:
            self.animation_event.cancel()