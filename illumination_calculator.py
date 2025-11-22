# illumination_calculator.py
import numpy as np

class IlluminationCalculator:
    """
    Класс, отвечающий за расчёт освещённости от точечного источника.
    Все расчёты выполняются в СИ (метры, Вт/м²).
    Входные и выходные координаты — в миллиметрах (для удобства GUI).
    """

    def calculate_illumination(self, W, H, Wres, Hres, xL, yL, zL, I0, circle_x, circle_y, circle_r):
        """
        Выполняет расчёт освещённости на плоскости.

        Параметры (все длины — в мм, кроме I0 — в Вт/ср):
            W, H: ширина и высота области (мм)
            Wres, Hres: разрешение по X и Y (пиксели)
            xL, yL, zL: координаты источника (мм)
            I0: сила излучения (Вт/ср)
            circle_x, circle_y, circle_r: центр и радиус круга (мм)

        Возвращает:
            image_data: нормированное изображение (uint8, 0–255, круг белый, фон чёрный)
            E: освещённость в Вт/м² (массив той же формы, что X, Y)
            X, Y: координатная сетка в мм (для визуализации)
            circle_mask: булев массив — где круг
            params: исходные параметры (в мм)
        """
        # --- Конвертация входных данных из мм в метры ---
        W_m = W / 1000.0
        H_m = H / 1000.0
        xL_m = xL / 1000.0
        yL_m = yL / 1000.0
        zL_m = zL / 1000.0
        circle_x_m = circle_x / 1000.0
        circle_y_m = circle_y / 1000.0
        circle_r_m = circle_r / 1000.0

        # --- Создание сетки в метрах ---
        x_m = np.linspace(-W_m / 2, W_m / 2, Wres)
        y_m = np.linspace(-H_m / 2, H_m / 2, Hres)
        X_m, Y_m = np.meshgrid(x_m, y_m)

        # --- Маска круга (в метрах) ---
        circle_mask = (X_m - circle_x_m) ** 2 + (Y_m - circle_y_m) ** 2 <= circle_r_m ** 2

        # --- Расчёт расстояния R и освещённости E ---
        dx = X_m - xL_m
        dy = Y_m - yL_m
        dz = zL_m
        R = np.sqrt(dx**2 + dy**2 + dz**2)

        E = np.zeros_like(X_m)  # Вт/м²

        with np.errstate(divide='ignore', invalid='ignore'):
            # Формула: E = I0 * cos(theta) / R^2 = I0 * z / R^3
            E[circle_mask] = (I0 * dz) / (R[circle_mask] ** 3)

        # --- Проверка, что круг попадает в область ---
        if not np.any(circle_mask):
            raise ValueError("Круг не пересекает расчётную область.")

        # --- Нормировка для изображения (только по точкам внутри круга) ---
        E_in_circle = E[circle_mask]
        E_min, E_max = E_in_circle.min(), E_in_circle.max()

        if E_max > E_min:
            E_norm = (E - E_min) / (E_max - E_min)
        else:
            E_norm = np.zeros_like(E)

        image_data = (E_norm * 255).astype(np.uint8)
        image_data[~circle_mask] = 0  # Вне круга — чёрный

        # --- Возвращаем координаты в мм для визуализации ---
        X_mm = X_m * 1000.0
        Y_mm = Y_m * 1000.0

        params = {
            'W': W, 'H': H, 'Wres': Wres, 'Hres': Hres,
            'xL': xL, 'yL': yL, 'zL': zL, 'I0': I0,
            'circle_x': circle_x, 'circle_y': circle_y, 'circle_r': circle_r
        }

        return image_data, E, X_mm, Y_mm, circle_mask, params

    def print_statistics(self, E, circle_mask, params, X_mm, Y_mm):
        """
        Выводит статистику освещённости в характерных точках и по кругу.
        E — в Вт/м², X_mm/Y_mm — координаты в мм.
        """
        E_flat = E[circle_mask]
        if E_flat.size == 0:
            print("Нет данных для статистики (область круга пуста).")
            return

        cx, cy, r = params['circle_x'], params['circle_y'], params['circle_r']

        points = [
            (cx, cy, "Центр круга"),
            (cx + r, cy, "Правая граница (X+)"),
            (cx - r, cy, "Левая граница (X-)"),
            (cx, cy + r, "Верхняя граница (Y+)"),
            (cx, cy - r, "Нижняя граница (Y-)"),
        ]

        print("\n" + "=" * 60)
        print("Освещённость в характерных точках (Вт/м²):")
        print("=" * 60)

        for px, py, desc in points:
            # Находим пиксель с минимальным расстоянием до (px, py)
            dist2 = (X_mm - px) ** 2 + (Y_mm - py) ** 2
            idx = np.unravel_index(np.argmin(dist2), dist2.shape)
            e_val = E[idx]
            print(f"{desc:25}: E = {e_val:.6e} Вт/м²")

        print("\n" + "-" * 60)
        print("Статистика освещённости в пределах круга:")
        print("-" * 60)
        print(f"Максимальная: {E_flat.max():.6e} Вт/м²")
        print(f"Минимальная:  {E_flat.min():.6e} Вт/м²")
        print(f"Средняя:       {E_flat.mean():.6e} Вт/м²")
        print("=" * 60)