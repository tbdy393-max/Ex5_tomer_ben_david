import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QSlider, QDoubleSpinBox, QAbstractSpinBox, QComboBox, QHBoxLayout, QVBoxLayout, QGridLayout, QGroupBox, QSizePolicy, QInputDialog
from about_window import AboutWindow
from graph_window import GraphWindow
from Body import Body


class HeatTransfer(QWidget):

    def __init__(self):
        super().__init__()
        self.about_window = AboutWindow()
        self.graph_window = GraphWindow(self)
        self.dt = 0.01
        self.equilibrium_difference = 0.1
        self.min_temperature = 0
        self.max_temperature = 200
        self.heater_powers = {"Body 1": 0, "Body 2": 0}
        self.bar_area_over_length = 0.02
        self.materials = {"Diamond": 1000.0, "Silver": 406.0, "Copper": 385.0, "Gold": 314.0, "Aluminum": 205.0, "Brass": 109.0, "Iron": 79.5, "Steel": 50.2, "Lead": 34.7, "Mercury": 8.3}
        self.body_materials = {"Water": 4186.0, "Ice": 2090.0, "Wood": 1700.0, "Aluminum": 897.0, "Glass": 840.0, "Steel": 490.0, "Iron": 449.0, "Copper": 385.0, "Silver": 235.0, "Gold": 129.0}
        self.counter = 0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []
        self.timer = QTimer(self)
        self.timer.setInterval(10)
        self.timer.timeout.connect(self.timer_method)
        self.setupUI()

    def setupUI(self):
        self.setWindowTitle("Heat Transfer")
        self.setGeometry(40, 60, 760, 520)

        self.left_slider = QSlider(Qt.Orientation.Vertical)
        self.left_slider.setRange(0, 200)
        self.left_slider.setValue(200)
        self.left_slider.valueChanged.connect(self.left_temperature_changed)

        self.left_title_label = QLabel("Body 1")
        self.left_title_label.setObjectName("body_title")
        self.left_body_label = QLabel()
        self.left_body_label.setMinimumSize(110, 150)
        self.left_body_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.left_body_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.right_title_label = QLabel("Body 2")
        self.right_title_label.setObjectName("body_title")
        self.right_body_label = QLabel()
        self.right_body_label.setMinimumSize(110, 150)
        self.right_body_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_body_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.right_slider = QSlider(Qt.Orientation.Vertical)
        self.right_slider.setRange(0, 200)
        self.right_slider.setValue(0)
        self.right_slider.valueChanged.connect(self.right_temperature_changed)

        self.connector_label = QLabel()
        self.connector_label.setFixedHeight(18)
        self.connector_label.setMinimumWidth(200)

        self.material_label = QLabel("Bar material")
        self.material_combo_box = QComboBox()
        self.material_combo_box.addItem("Custom")
        for material in self.materials:
            self.material_combo_box.addItem(material)

        self.conductivity_label = QLabel("Conductivity (0.01 - 20)")
        self.conductivity_label.setObjectName("hint")
        self.conductivity_box = self.create_spin_box(0.01, 20, 1, " J/s°C")
        self.conductivity_box.setDecimals(3)
        self.conductivity_box.setMinimumWidth(130)
        self.material_combo_box.currentTextChanged.connect(self.material_changed)
        self.conductivity_box.valueChanged.connect(self.conductivity_changed)

        self.time_label = QLabel("0.0 s")
        self.time_label.setObjectName("time")
        self.time_label.setMinimumWidth(140)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.speed_label = QLabel("Speed")
        self.speed_combo_box = QComboBox()
        self.speed_combo_box.addItem("x1")
        self.speed_combo_box.addItem("x10")
        self.speed_combo_box.addItem("x100")

        self.left_temperature_label = QLabel("Temp.")
        self.left_temperature_box = self.create_spin_box(0, 200, 200, " °C")
        self.left_temperature_box.setReadOnly(True)
        self.left_temperature_box.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.left_mass_label = QLabel("Mass")
        self.left_mass_box = self.create_spin_box(1, 1000, 10, " kg")
        self.left_heat_capacity_label = QLabel("H. Cap.")
        self.left_heat_capacity_box = self.create_spin_box(1, 5000, 1, " J/kg°C")
        self.left_material_label = QLabel("Material")
        self.left_material_combo_box = self.create_body_material_combo_box()
        self.left_material_combo_box.currentTextChanged.connect(lambda material: self.body_material_changed(material, self.left_heat_capacity_box))
        self.left_heat_capacity_box.valueChanged.connect(lambda value: self.heat_capacity_changed(value, self.left_material_combo_box))

        self.right_temperature_label = QLabel("Temp.")
        self.right_temperature_box = self.create_spin_box(0, 200, 0, " °C")
        self.right_temperature_box.setReadOnly(True)
        self.right_temperature_box.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.right_mass_label = QLabel("Mass")
        self.right_mass_box = self.create_spin_box(1, 1000, 10, " kg")
        self.right_heat_capacity_label = QLabel("H. Cap.")
        self.right_heat_capacity_box = self.create_spin_box(1, 5000, 1, " J/kg°C")
        self.right_material_label = QLabel("Material")
        self.right_material_combo_box = self.create_body_material_combo_box()
        self.right_material_combo_box.currentTextChanged.connect(lambda material: self.body_material_changed(material, self.right_heat_capacity_box))
        self.right_heat_capacity_box.valueChanged.connect(lambda value: self.heat_capacity_changed(value, self.right_material_combo_box))

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("start")
        self.start_button.setMinimumHeight(44)
        self.start_button.setCheckable(True)
        self.start_button.toggled.connect(self.start_stop_button_method)

        self.graphs_button = QPushButton("Graphs")
        self.graphs_button.setObjectName("secondary")
        self.graphs_button.setMinimumHeight(30)
        self.graphs_button.clicked.connect(self.graphs_clicked)

        self.about_button = QPushButton("About")
        self.about_button.setObjectName("secondary")
        self.about_button.setMinimumHeight(30)
        self.about_button.clicked.connect(self.about_clicked)

        self.left_heater_button = QPushButton("Heat Body 1")
        self.left_heater_button.setObjectName("heater")
        self.left_heater_button.setMinimumHeight(30)
        self.left_heater_button.setCheckable(True)
        self.left_heater_button.toggled.connect(lambda is_on: self.heater_toggled(is_on, self.left_heater_button, "Body 1"))

        self.right_heater_button = QPushButton("Heat Body 2")
        self.right_heater_button.setObjectName("heater")
        self.right_heater_button.setMinimumHeight(30)
        self.right_heater_button.setCheckable(True)
        self.right_heater_button.toggled.connect(lambda is_on: self.heater_toggled(is_on, self.right_heater_button, "Body 2"))

        self.restart_button = QPushButton("Restart")
        self.restart_button.setObjectName("restart")
        self.restart_button.setMinimumHeight(30)
        self.restart_button.clicked.connect(self.restart_clicked)

        material_layout = QHBoxLayout()
        material_layout.addStretch()
        material_layout.addWidget(self.material_label)
        material_layout.addSpacing(6)
        material_layout.addWidget(self.material_combo_box)
        material_layout.addStretch()

        speed_layout = QHBoxLayout()
        speed_layout.addStretch()
        speed_layout.addWidget(self.speed_label)
        speed_layout.addSpacing(6)
        speed_layout.addWidget(self.speed_combo_box)
        speed_layout.addStretch()

        center_layout = QVBoxLayout()
        center_layout.addStretch()
        center_layout.addLayout(material_layout)
        center_layout.addSpacing(10)
        center_layout.addWidget(self.conductivity_label, alignment=Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.conductivity_box, alignment=Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(16)
        center_layout.addWidget(self.connector_label)
        center_layout.addSpacing(12)
        center_layout.addWidget(self.time_label, alignment=Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(6)
        center_layout.addLayout(speed_layout)
        center_layout.addStretch()

        left_body_layout = QVBoxLayout()
        left_body_layout.addWidget(self.left_title_label, alignment=Qt.AlignmentFlag.AlignCenter)
        left_body_layout.addWidget(self.left_body_label, 1)

        right_body_layout = QVBoxLayout()
        right_body_layout.addWidget(self.right_title_label, alignment=Qt.AlignmentFlag.AlignCenter)
        right_body_layout.addWidget(self.right_body_label, 1)

        top_layout = QHBoxLayout()
        top_layout.setSpacing(0)
        top_layout.addWidget(self.left_slider)
        top_layout.addSpacing(15)
        top_layout.addLayout(left_body_layout, 1)
        top_layout.addLayout(center_layout, 2)
        top_layout.addLayout(right_body_layout, 1)
        top_layout.addSpacing(15)
        top_layout.addWidget(self.right_slider)

        left_group_layout = QGridLayout()
        left_group_layout.addWidget(self.left_temperature_label, 0, 0)
        left_group_layout.addWidget(self.left_temperature_box, 0, 1)
        left_group_layout.addWidget(self.left_mass_label, 1, 0)
        left_group_layout.addWidget(self.left_mass_box, 1, 1)
        left_group_layout.addWidget(self.left_material_label, 2, 0)
        left_group_layout.addWidget(self.left_material_combo_box, 2, 1)
        left_group_layout.addWidget(self.left_heat_capacity_label, 3, 0)
        left_group_layout.addWidget(self.left_heat_capacity_box, 3, 1)
        left_group_layout.addWidget(self.left_heater_button, 4, 0, 1, 2)
        left_group = QGroupBox("Body 1")
        left_group.setLayout(left_group_layout)

        right_group_layout = QGridLayout()
        right_group_layout.addWidget(self.right_temperature_label, 0, 0)
        right_group_layout.addWidget(self.right_temperature_box, 0, 1)
        right_group_layout.addWidget(self.right_mass_label, 1, 0)
        right_group_layout.addWidget(self.right_mass_box, 1, 1)
        right_group_layout.addWidget(self.right_material_label, 2, 0)
        right_group_layout.addWidget(self.right_material_combo_box, 2, 1)
        right_group_layout.addWidget(self.right_heat_capacity_label, 3, 0)
        right_group_layout.addWidget(self.right_heat_capacity_box, 3, 1)
        right_group_layout.addWidget(self.right_heater_button, 4, 0, 1, 2)
        right_group = QGroupBox("Body 2")
        right_group.setLayout(right_group_layout)

        buttons_layout = QVBoxLayout()
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addSpacing(6)
        buttons_layout.addWidget(self.graphs_button)
        buttons_layout.addWidget(self.about_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.restart_button)

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(15)
        bottom_layout.addWidget(left_group, 2)
        bottom_layout.addLayout(buttons_layout, 1)
        bottom_layout.addWidget(right_group, 2)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(18, 14, 18, 18)
        main_layout.addLayout(top_layout, 1)
        main_layout.addSpacing(10)
        main_layout.addLayout(bottom_layout)
        self.setLayout(main_layout)
        self.set_body_color(self.left_body_label, 200)
        self.set_body_color(self.right_body_label, 0)

    def create_body_material_combo_box(self):
        combo_box = QComboBox()
        combo_box.addItem("Custom")
        for material in self.body_materials:
            combo_box.addItem(material)
        return combo_box

    def body_material_changed(self, material, heat_capacity_box):
        if material != "Custom":
            heat_capacity_box.setValue(self.body_materials[material])

    def heat_capacity_changed(self, value, material_combo_box):
        material = material_combo_box.currentText()
        if material != "Custom" and value != self.body_materials[material]:
            material_combo_box.setCurrentText("Custom")

    def create_spin_box(self, minimum, maximum, value, suffix):
        spin_box = QDoubleSpinBox()
        spin_box.setMinimumWidth(120)
        spin_box.setRange(minimum, maximum)
        spin_box.setDecimals(2)
        spin_box.setValue(value)
        spin_box.setSuffix(suffix)
        return spin_box

    def left_temperature_changed(self):
        temperature = self.left_slider.value()
        self.left_temperature_box.setValue(temperature)
        self.set_body_color(self.left_body_label, temperature)

    def right_temperature_changed(self):
        temperature = self.right_slider.value()
        self.right_temperature_box.setValue(temperature)
        self.set_body_color(self.right_body_label, temperature)

    def set_body_color(self, label, temperature):
        temperature = min(max(temperature, self.min_temperature), self.max_temperature)
        red = int(temperature / 200 * 255)
        label.setText(f"{temperature:.1f} °C")
        label.setStyleSheet(f"background-color: rgb({red}, 0, 0); color: white; border-radius: 16px; font-size: 22px; font-weight: bold;")
        self.update_connector_color()

    def update_connector_color(self):
        left_red = int(self.left_temperature_box.value() / 200 * 255)
        right_red = int(self.right_temperature_box.value() / 200 * 255)
        self.connector_label.setStyleSheet(f"background-color: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 rgb({left_red}, 0, 0), stop: 1 rgb({right_red}, 0, 0)); border-radius: 9px;")

    def material_changed(self, material):
        if material != "Custom":
            self.conductivity_box.setValue(self.material_conductivity(material))

    def conductivity_changed(self, value):
        material = self.material_combo_box.currentText()
        if material != "Custom" and value != self.material_conductivity(material):
            self.material_combo_box.setCurrentText("Custom")

    def material_conductivity(self, material):
        return round(self.materials[material] * self.bar_area_over_length, 3)

    def start_stop_button_method(self):
        if self.start_button.isChecked():
            self.start_button.setText("Stop")
            self.body1 = Body(self.left_mass_box.value(), self.left_heat_capacity_box.value(), self.left_temperature_box.value())
            self.body2 = Body(self.right_mass_box.value(), self.right_heat_capacity_box.value(), self.right_temperature_box.value())
            self.counter = 0
            self.time_label.setText("0.0 s")
            self.time_history = [0]
            self.body1_temp_history = [self.body1.temperature]
            self.body2_temp_history = [self.body2.temperature]
            self.timer.start()
        else:
            self.start_button.setText("Start")
            self.timer.stop()

    def timer_method(self):
        steps = int(self.speed_combo_box.currentText()[1:])
        for i in range(steps):
            self.simulation_step()
            if self.should_stop():
                break

        temperature_1 = self.body1.temperature
        temperature_2 = self.body2.temperature
        self.left_slider.setValue(round(temperature_1))
        self.right_slider.setValue(round(temperature_2))
        self.left_temperature_box.setValue(temperature_1)
        self.right_temperature_box.setValue(temperature_2)
        self.set_body_color(self.left_body_label, temperature_1)
        self.set_body_color(self.right_body_label, temperature_2)
        self.time_label.setText(f"{self.counter * self.dt:.1f} s")

        if self.should_stop():
            self.start_button.setChecked(False)

    def simulation_step(self):
        conductivity = self.conductivity_box.value()
        heat_rate_1 = conductivity * (self.body2.temperature - self.body1.temperature)
        heat_rate_2 = conductivity * (self.body1.temperature - self.body2.temperature)
        heat_1 = heat_rate_1 * self.dt + self.heater_powers["Body 1"] * self.dt
        heat_2 = heat_rate_2 * self.dt + self.heater_powers["Body 2"] * self.dt
        temperature_1 = self.body1.add_heat(heat_1)
        temperature_2 = self.body2.add_heat(heat_2)

        self.counter += 1
        self.time_history.append(self.counter * self.dt)
        self.body1_temp_history.append(temperature_1)
        self.body2_temp_history.append(temperature_2)

    def should_stop(self):
        if self.body1.temperature >= self.max_temperature or self.body2.temperature >= self.max_temperature:
            return True
        if self.body1.temperature < self.min_temperature or self.body2.temperature < self.min_temperature:
            return True
        gap = self.body1.temperature - self.body2.temperature
        heat_capacity_1 = self.body1.mass * self.body1.heat_capacity
        heat_capacity_2 = self.body2.mass * self.body2.heat_capacity
        heating_difference = self.heater_powers["Body 1"] / heat_capacity_1 - self.heater_powers["Body 2"] / heat_capacity_2
        steady_gap = heating_difference / (self.conductivity_box.value() * (1 / heat_capacity_1 + 1 / heat_capacity_2))
        return abs(gap - steady_gap) < self.equilibrium_difference

    def heater_toggled(self, is_on, button, body_name):
        if is_on:
            power, ok = QInputDialog.getDouble(self, f"Heat {body_name}", f"Power added to {body_name} [W]\n(negative = the body loses heat):", 50, -1000, 1000, 1)
            if ok and power > 0:
                self.heater_powers[body_name] = power
                button.setText(f"Heating {body_name}: {power:.1f} W")
            elif ok and power < 0:
                self.heater_powers[body_name] = power
                button.setText(f"Cooling {body_name}: {power:.1f} W")
            else:
                button.setChecked(False)
        else:
            self.heater_powers[body_name] = 0
            button.setText(f"Heat {body_name}")

    def restart_clicked(self):
        self.start_button.setChecked(False)
        self.left_heater_button.setChecked(False)
        self.right_heater_button.setChecked(False)
        self.material_combo_box.setCurrentText("Custom")
        self.left_material_combo_box.setCurrentText("Custom")
        self.right_material_combo_box.setCurrentText("Custom")
        self.conductivity_box.setValue(1)
        self.left_mass_box.setValue(10)
        self.right_mass_box.setValue(10)
        self.left_heat_capacity_box.setValue(1)
        self.right_heat_capacity_box.setValue(1)
        self.speed_combo_box.setCurrentText("x1")
        self.left_slider.setValue(200)
        self.right_slider.setValue(0)
        self.left_temperature_changed()
        self.right_temperature_changed()
        self.counter = 0
        self.time_label.setText("0.0 s")
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []
        self.graph_window.clear_clicked()

    def graphs_clicked(self):
        self.graph_window.show()

    def about_clicked(self):
        self.about_window.show()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    with open("style.qss") as f:
        app.setStyleSheet(f.read())
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())