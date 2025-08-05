from kivy.uix.button import Button
class StartStopButton(Button):
    def __init__(self, animated_arrows, pressure_arrow, simple_gauge_arrow, vsi_arrow, altimeter_arrow, flight_display_circle, multi_function_display, **kwargs):
        super().__init__(**kwargs)
        self.animated_arrows = animated_arrows
        self.pressure_arrow = pressure_arrow
        self.simple_gauge_arrow = simple_gauge_arrow
        self.vsi_arrow = vsi_arrow
        self.altimeter_arrow = altimeter_arrow
        self.flight_display_circle = flight_display_circle
        self.multi_function_display = multi_function_display
        self.is_running = False
        self.text = "Start"
        self.size = (100, 50)
        self.pos = (700, 450)
        self.background_color = (0, 1, 0, 1)
        self.bind(on_press=self.toggle_animation)
    def toggle_animation(self, instance):
        if self.is_running:
            self.animated_arrows.stop_animation()
            self.pressure_arrow.stop_animation()
            self.simple_gauge_arrow.stop_animation()
            self.vsi_arrow.stop_animation()
            self.altimeter_arrow.stop_animation()
            self.flight_display_circle.stop_animation()
            self.multi_function_display.stop_animation()
            self.text = "Start"
            self.background_color = (0, 1, 0, 1)
        else:
            self.animated_arrows.start_animation()
            self.pressure_arrow.start_animation()
            self.simple_gauge_arrow.start_animation()
            self.vsi_arrow.start_animation()
            self.altimeter_arrow.start_animation()
            self.flight_display_circle.start_animation()
            self.multi_function_display.start_animation()
            self.text = "Stop"
            self.background_color = (1, 0, 0, 1)
        self.is_running = not self.is_running