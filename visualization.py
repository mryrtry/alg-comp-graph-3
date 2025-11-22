# visualization.py
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

class Visualization:
    """
    Класс, отвечающий за визуализацию освещенности и сечения.
    """

    def __init__(self):
        self.fig = None
        self.canvas = None

    def setup_canvas(self, parent_frame):
        """
        Инициализирует холст matplotlib внутри tkinter фрейма.
        """
        self.fig = Figure(figsize=(10, 5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def visualize(self, image_data, E, X, Y, circle_mask, params):
        """
        Очищает фигуру и рисует на ней карту освещенности и график сечения.
        """
        if self.fig is None or self.canvas is None:
            raise RuntimeError("Canvas не инициализирован. Вызовите setup_canvas сначала.")

        self.fig.clear()

        # --- Подграфик 1: Карта освещенности ---
        ax1 = self.fig.add_subplot(121)
        ax1.imshow(image_data, cmap='gray', extent=[X.min(), X.max(), Y.min(), Y.max()], origin='lower')
        ax1.plot(params['xL'], params['yL'], 'bx', markersize=8, label='Источник света')
        ax1.plot(params['circle_x'], params['circle_y'], 'ro', markersize=6, label='Центр круга')
        ax1.set_title('Карта освещённости')
        ax1.set_xlabel('X [мм]')
        ax1.set_ylabel('Y [мм]')
        ax1.legend()
        ax1.grid(True, linestyle='--', alpha=0.5)

        # --- Подграфик 2: Сечение при Y=0 ---
        ax2 = self.fig.add_subplot(122)
        y_target = 0.0
        y_vals = Y[:, 0]  # столбец Y-координат
        y_idx = np.argmin(np.abs(y_vals - y_target))
        e_slice = E[y_idx, :]
        x_slice = X[0, :]

        # Проверка пересечения с кругом
        if abs(y_target - params['circle_y']) <= params['circle_r']:
            dx = np.sqrt(params['circle_r']**2 - (y_target - params['circle_y'])**2)
            x1 = params['circle_x'] - dx
            x2 = params['circle_x'] + dx
            ax2.axvline(x1, color='r', linestyle='--', linewidth=1, label='Границы круга')
            ax2.axvline(x2, color='r', linestyle='--', linewidth=1)
        else:
            ax2.text(0.5, 0.5, 'Сечение Y=0\nне пересекает круг',
                     transform=ax2.transAxes, ha='center', va='center',
                     bbox=dict(boxstyle="round,pad=0.3", facecolor="orange", alpha=0.5))

        ax2.plot(x_slice, e_slice, 'b-', linewidth=2, label='Освещённость E(X)')
        ax2.set_title(f'Сечение освещённости (Y = {y_target:.0f} мм)')
        ax2.set_xlabel('X [мм]')
        ax2.set_ylabel('E [Вт/м²]')
        ax2.set_ylim(bottom=0)
        ax2.grid(True, linestyle='--', alpha=0.5)
        ax2.legend()

        self.fig.tight_layout()
        self.canvas.draw()

    # visualization.py

    def save_illumination_as_seen(self, image_data, X, Y, filename='illumination_as_seen.png', dpi=150):
        """
        Сохраняет карту освещённости ТОЧНО в том виде, как она отображается в GUI:
        - В физическом масштабе (мм)
        - С правильным соотношением сторон (W / H)
        - Без осей, без сетки, без подписей
        - Только изображение, как на левой панели

        Не использует Wres/Hres напрямую — опирается на X, Y (в мм).
        """
        import matplotlib.pyplot as plt

        # Определяем физические границы (в мм)
        x_min, x_max = X.min(), X.max()
        y_min, y_max = Y.min(), Y.max()

        # Физическое соотношение сторон
        physical_width_mm = x_max - x_min
        physical_height_mm = y_max - y_min
        aspect_ratio = physical_width_mm / physical_height_mm  # W / H

        # Задаём размер фигуры в дюймах так, чтобы пропорции совпадали
        # Берём высоту = 6 дюймов, ширина = 6 * aspect_ratio
        fig_height_inch = 6
        fig_width_inch = fig_height_inch * aspect_ratio

        # Создаём фигуру
        fig = plt.figure(figsize=(fig_width_inch, fig_height_inch), dpi=dpi)
        ax = fig.add_axes([0, 0, 1, 1])  # оси занимают всю фигуру, без полей
        ax.set_axis_off()

        # Отображаем изображение точно как в GUI
        ax.imshow(
            image_data,
            cmap='gray',
            extent=[x_min, x_max, y_min, y_max],
            origin='lower',
            aspect='auto'  # важно: чтобы не исказить пропорции при рендеринге
        )

        # Сохраняем без отступов
        fig.savefig(
            filename,
            dpi=dpi,
            bbox_inches='tight',
            pad_inches=0,
            facecolor='white'
        )
        plt.close(fig)
        print(f"Изображение сохранено как '{filename}' с соотношением {aspect_ratio:.3f} (W/H)")