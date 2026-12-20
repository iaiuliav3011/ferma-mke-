import io
import math
import re
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from sortament_db import get_full_sortament

st.set_page_config(page_title="3D/2D Расчет фермы МКЭ + СП 16.13330", layout="wide")
st.title("Расчет фермы МКЭ с проверками по 1 и 2 ГПС (СП 16.13330 / СП 20.13330)")

@st.cache_data
def load_sortament():
    return get_full_sortament()

SORTAMENT = load_sortament()

STEEL_GRADES = {
    "C245 (Ry = 240 МПа)": {"Ry": 240.0, "E": 206000.0},
    "C255 (Ry = 245 МПа)": {"Ry": 245.0, "E": 206000.0},
    "C345 (Ry = 320 МПа)": {"Ry": 320.0, "E": 206000.0},
    "C355 (Ry = 345 МПа)": {"Ry": 345.0, "E": 206000.0},
    "C390 (Ry = 380 МПа)": {"Ry": 380.0, "E": 206000.0},
}
def get_preset_data(preset_name):
    if preset_name == "Плоская трапецеидальная ферма (Молодечно, L=18 м)":
        nodes = pd.DataFrame([
            {"Узел": 0, "Х, м": 0.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": True, "Опора Y": True, "Опора Z": True},
            {"Узел": 1, "Х, м": 3.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 2, "Х, м": 6.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 3, "Х, м": 9.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 4, "Х, м": 12.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 5, "Х, м": 15.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 6, "Х, м": 18.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": True},
            {"Узел": 7, "Х, м": 0.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 8, "Х, м": 3.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 9, "Х, м": 6.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 10, "Х, м": 9.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 11, "Х, м": 12.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 12, "Х, м": 15.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 13, "Х, м": 18.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
        ])
        cat_sq = "Трубы квадратные (ГОСТ 30245)"
        elements = pd.DataFrame([
            {"Стержень": 1, "Узел 1": 0, "Узел 2": 1, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 2, "Узел 1": 1, "Узел 2": 2, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 3, "Узел 1": 2, "Узел 2": 3, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 4, "Узел 1": 3, "Узел 2": 4, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 5, "Узел 1": 4, "Узел 2": 5, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 6, "Узел 1": 5, "Узел 2": 6, "Группа": "Нижний пояс", "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 7, "Узел 1": 7, "Узел 2": 8, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 8, "Узел 1": 8, "Узел 2": 9, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 9, "Узел 1": 9, "Узел 2": 10, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 10, "Узел 1": 10, "Узел 2": 11, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 11, "Узел 1": 11, "Узел 2": 12, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 12, "Узел 1": 12, "Узел 2": 13, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 13, "Узел 1": 0, "Узел 2": 7, "Группа": "Опорная стойка", "Категория": cat_sq, "Профиль": "100x100x4", "μ_ef": 0.8},
            {"Стержень": 14, "Узел 1": 1, "Узел 2": 8, "Группа": "Стойка", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 15, "Узел 1": 2, "Узел 2": 9, "Группа": "Стойка", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 16, "Узел 1": 3, "Узел 2": 10, "Группа": "Стойка", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 17, "Узел 1": 4, "Узел 2": 11, "Группа": "Стойка", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 18, "Узел 1": 5, "Узел 2": 12, "Группа": "Стойка", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 19, "Узел 1": 6, "Узел 2": 13, "Группа": "Опорная стойка", "Категория": cat_sq, "Профиль": "100x100x4", "μ_ef": 0.8},
            {"Стержень": 20, "Узел 1": 0, "Узел 2": 8, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "90x90x4", "μ_ef": 0.8},
            {"Стержень": 21, "Узел 1": 1, "Узел 2": 7, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 22, "Узел 1": 1, "Узел 2": 9, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 23, "Узел 1": 2, "Узел 2": 8, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 24, "Узел 1": 2, "Узел 2": 10, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 25, "Узел 1": 3, "Узел 2": 9, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 26, "Узел 1": 3, "Узел 2": 11, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 27, "Узел 1": 4, "Узел 2": 10, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 28, "Узел 1": 4, "Узел 2": 12, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 29, "Узел 1": 5, "Узел 2": 11, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 30, "Узел 1": 5, "Узел 2": 13, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "80x80x3", "μ_ef": 0.8},
            {"Стержень": 31, "Узел 1": 6, "Узел 2": 12, "Группа": "Раскос", "Категория": cat_sq, "Профиль": "90x90x4", "μ_ef": 0.8},
        ])
        loads = pd.DataFrame([
            {"Узел": 8, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 9, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 10, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 11, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 12, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 1, "Загружение": "L2", "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -98.10},
            {"Узел": 1, "Загружение": "L3", "Fx, кН": 49.05, "Fy, кН": 0.0, "Fz, кН": 0.0},
        ])
        return nodes, elements, loads
    else:
        nodes = pd.DataFrame([
            {"Узел": 0, "Х, м": 0.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": True, "Опора Y": True, "Опора Z": True},
            {"Узел": 1, "Х, м": 3.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": True, "Опора Y": True, "Опора Z": True},
            {"Узел": 2, "Х, м": 3.0, "Y, м": 3.0, "Z, м": 0.0, "Опора X": True, "Опора Y": True, "Опора Z": True},
            {"Узел": 3, "Х, м": 0.0, "Y, м": 3.0, "Z, м": 0.0, "Опора X": True, "Опора Y": True, "Опора Z": True},
            {"Узел": 4, "Х, м": 0.5, "Y, м": 0.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 5, "Х, м": 2.5, "Y, м": 0.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 6, "Х, м": 2.5, "Y, м": 2.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 7, "Х, м": 0.5, "Y, м": 2.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
        ])
        cat_rd = "Трубы электросварные круглые (ГОСТ 10704)"
        elements = pd.DataFrame([
            {"Стержень": 1, "Узел 1": 0, "Узел 2": 4, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 2, "Узел 1": 1, "Узел 2": 5, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 3, "Узел 1": 2, "Узел 2": 6, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 4, "Узел 1": 3, "Узел 2": 7, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 5, "Узел 1": 4, "Узел 2": 5, "Группа": "Распорка", "Категория": cat_rd, "Профиль": "76x3", "μ_ef": 1.0},
            {"Стержень": 6, "Узел 1": 5, "Узел 2": 6, "Группа": "Распорка", "Категория": cat_rd, "Профиль": "76x3", "μ_ef": 1.0},
            {"Стержень": 7, "Узел 1": 6, "Узел 2": 7, "Группа": "Распорка", "Категория": cat_rd, "Профиль": "76x3", "μ_ef": 1.0},
            {"Стержень": 8, "Узел 1": 7, "Узел 2": 4, "Группа": "Распорка", "Категория": cat_rd, "Профиль": "76x3", "μ_ef": 1.0},
            {"Стержень": 9, "Узел 1": 0, "Узел 2": 5, "Группа": "Раскос", "Категория": cat_rd, "Профиль": "60x3", "μ_ef": 0.8},
            {"Стержень": 10, "Узел 1": 1, "Узел 2": 6, "Группа": "Раскос", "Категория": cat_rd, "Профиль": "60x3", "μ_ef": 0.8},
            {"Стержень": 11, "Узел 1": 2, "Узел 2": 7, "Группа": "Раскос", "Категория": cat_rd, "Профиль": "60x3", "μ_ef": 0.8},
            {"Стержень": 12, "Узел 1": 3, "Узел 2": 4, "Группа": "Раскос", "Категория": cat_rd, "Профиль": "60x3", "μ_ef": 0.8},
            {"Стержень": 13, "Узел 1": 4, "Узел 2": 6, "Группа": "Связь", "Категория": cat_rd, "Профиль": "60x3", "μ_ef": 0.8},
        ])
        loads = pd.DataFrame([
            {"Узел": 4, "Загружение": "L1", "Fx, кН": 15.0, "Fy, кН": 0.0, "Fz, кН": -50.0},
            {"Узел": 5, "Загружение": "L2", "Fx, кН": 15.0, "Fy, кН": 0.0, "Fz, кН": -50.0},
            {"Узел": 6, "Загружение": "L3", "Fx, кН": 0.0, "Fy, кН": 10.0, "Fz, кН": -50.0},
            {"Узел": 7, "Загружение": "L1", "Fx, кН": 0.0, "Fy, кН": 10.0, "Fz, кН": -50.0},
        ])
        return nodes, elements, loads

def get_section_properties(category, profile):
    cat_obj = SORTAMENT.get(category, {})
    if isinstance(cat_obj, pd.DataFrame):
        sub = cat_obj[cat_obj.iloc[:, 0].astype(str) == str(profile)]
        row = sub.iloc[0] if not sub.empty else cat_obj.iloc[0]
        vals = [float(x) for x in row.iloc[1:4]]
        return (vals[0], vals[1], vals[2] if len(vals) > 2 else vals[0] * 0.785)
    if isinstance(cat_obj, dict):
        item = cat_obj.get(profile) or (next(iter(cat_obj.values())) if cat_obj else None)
        if isinstance(item, dict):
            a = float(item.get("A", item.get("area", 10.0)))
            i = float(item.get("i_min", item.get("imin", item.get("i", 2.0))))
            m = float(item.get("mass", item.get("m", a * 0.785)))
            return (a, i, m)
        if isinstance(item, (list, tuple)):
            return (float(item[0]), float(item[1]), float(item[2]) if len(item) > 2 else float(item[0]) * 0.785)
    return (10.0, 2.0, 7.85)

def calc_phi_sp(lam, Ry, E=206000.0):
    if lam <= 0.1:
        return 1.0
    lam_bar = lam * math.sqrt(Ry / E)
    if lam_bar <= 0.4:
        return 1.0
    delta = 9.87 * (1.0 - 0.03 * lam_bar) + 0.06 * lam_bar
    val = delta + lam_bar ** 2
    disc = max(0.0, val ** 2 - 4.0 * 7.6 * (lam_bar ** 2))
    phi = (val - math.sqrt(disc)) / (2.0 * (lam_bar ** 2)) if lam_bar > 0 else 1.0
    return max(0.05, min(1.0, phi))
def run_fem_analysis(nodes_df, elements_df, loads_df, steel_grade, gamma_c, add_self_weight, span_m, defl_ratio):
    ndf = nodes_df.copy().reset_index(drop=True)
    x_col = "Х, м" if "Х, м" in ndf.columns else "X, м"
    y_col = "Y, м" if "Y, м" in ndf.columns else "Ү, м"

    n_nodes = len(ndf)
    ndof = 3 * n_nodes
    node_id_to_idx = {int(row["Узел"]): idx for idx, row in ndf.iterrows()}

    E_mpa = STEEL_GRADES[steel_grade]["E"]
    Ry_mpa = STEEL_GRADES[steel_grade]["Ry"]
    E_kpa = E_mpa * 1000.0
    Ry_kpa = Ry_mpa * 1000.0

    K = np.zeros((ndof, ndof), dtype=float)
    F = np.zeros(ndof, dtype=float)

    for _, lrow in loads_df.iterrows():
        nid = int(lrow["Узел"])
        if nid in node_id_to_idx:
            idx = node_id_to_idx[nid]
            F[3 * idx + 0] += float(lrow.get("Fx, кН", 0.0) or 0.0)
            F[3 * idx + 1] += float(lrow.get("Fy, кН", 0.0) or 0.0)
            F[3 * idx + 2] += float(lrow.get("Fz, кН", 0.0) or 0.0)

    elem_cache = []
    for _, erow in elements_df.iterrows():
        n1, n2 = int(erow["Узел 1"]), int(erow["Узел 2"])
        i1, i2 = node_id_to_idx[n1], node_id_to_idx[n2]
        p1 = np.array([float(ndf.loc[i1, x_col]), float(ndf.loc[i1, y_col]), float(ndf.loc[i1, "Z, м"])])
        p2 = np.array([float(ndf.loc[i2, x_col]), float(ndf.loc[i2, y_col]), float(ndf.loc[i2, "Z, м"])])
        vec = p2 - p1
        L = float(np.linalg.norm(vec))
        if L < 1e-6:
            raise ValueError(f"Нулевая длина стержня между узлами {n1} и {n2}")
        cx, cy, cz = vec / L
        A_cm2, i_min, mass_kg_m = get_section_properties(erow["Категория"], erow["Профиль"])
        A_m2 = A_cm2 * 1e-4

        if add_self_weight:
            w_kn = (mass_kg_m * L * 9.81 / 1000.0) * 1.05
            F[3 * i1 + 2] -= 0.5 * w_kn
            F[3 * i2 + 2] -= 0.5 * w_kn

        k_loc = (E_kpa * A_m2) / L
        T = np.array([cx, cy, cz, -cx, -cy, -cz])
        ke = k_loc * np.outer(T, T)
        dofs = [3 * i1, 3 * i1 + 1, 3 * i1 + 2, 3 * i2, 3 * i2 + 1, 3 * i2 + 2]
        for r_i, dr in enumerate(dofs):
            for c_i, dc in enumerate(dofs):
                K[dr, dc] += ke[r_i, c_i]

        elem_cache.append((erow, i1, i2, p1, p2, L, cx, cy, cz, A_cm2, A_m2, i_min, mass_kg_m))
    fixed_dofs = []
    for idx, nrow in ndf.iterrows():
        if bool(nrow.get("Опора X", False)):
            fixed_dofs.append(3 * idx + 0)
        if bool(nrow.get("Опора Y", False)):
            fixed_dofs.append(3 * idx + 1)
        if bool(nrow.get("Опора Z", False)):
            fixed_dofs.append(3 * idx + 2)

    free_dofs = [d for d in range(ndof) if d not in set(fixed_dofs)]
    U = np.zeros(ndof, dtype=float)
    if free_dofs:
        K_ff = K[np.ix_(free_dofs, free_dofs)]
        F_f = F[free_dofs]
        U[free_dofs] = np.linalg.solve(K_ff, F_f)

    R = K @ U - F

    nodes_out = []
    for idx, nrow in ndf.iterrows():
        nodes_out.append({
            "Узел": int(nrow["Узел"]),
            "ux, мм": round(U[3 * idx + 0] * 1000.0, 2),
            "uy, мм": round(U[3 * idx + 1] * 1000.0, 2),
            "uz, мм": round(U[3 * idx + 2] * 1000.0, 2),
            "Rx, кН": round(R[3 * idx + 0], 2),
            "Ry, кН": round(R[3 * idx + 1], 2),
            "Rz, кН": round(R[3 * idx + 2], 2),
        })

    elems_out = []
    for erow, i1, i2, p1, p2, L, cx, cy, cz, A_cm2, A_m2, i_min, mass_kg_m in elem_cache:
        du = np.array([
            U[3 * i2 + 0] - U[3 * i1 + 0],
            U[3 * i2 + 1] - U[3 * i1 + 1],
            U[3 * i2 + 2] - U[3 * i1 + 2],
        ])
        dL = float(np.dot(du, np.array([cx, cy, cz])))
        N_kn = (E_kpa * A_m2 / L) * dL
        sigma_mpa = (N_kn / A_m2) / 1000.0

        mu_ef = float(erow.get("μ_ef", 1.0) or 1.0)
        lam = (mu_ef * L * 100.0) / i_min if i_min > 0 else 0.0
        k_str = abs(N_kn) / (A_m2 * Ry_kpa * gamma_c) if (A_m2 * Ry_kpa * gamma_c) > 0 else 0.0
        if N_kn < -0.05:
            phi = calc_phi_sp(lam, Ry_mpa, E_mpa)
            k_stab = abs(N_kn) / (phi * A_m2 * Ry_kpa * gamma_c)
        else:
            phi = 1.0
            k_stab = 0.0

        elems_out.append({
            "Стержень": int(erow["Стержень"]),
            "Узел 1": int(erow["Узел 1"]),
            "Узел 2": int(erow["Узел 2"]),
            "Группа": erow.get("Группа", "Раскос"),
            "Профиль": erow["Профиль"],
            "Длина L, м": round(L, 3),
            "Усилие N, кН": N_kn,
            "Напряжение σ, МПа": sigma_mpa,
            "Гибкость λ": round(lam, 1),
            "Коэф. φ": round(phi, 3),
            "К_исп прочн.": round(k_str, 3),
            "К_исп уст.": round(k_stab, 3),
            "_p1": p1,
            "_p2": p2,
        })

    return pd.DataFrame(nodes_out), pd.DataFrame(elems_out)

def compute_combo_forces(
    nodes_df, elems_df, loads_df, rsu_df,
    steel_grade, gamma_c, add_self_weight, span_m, defl_ratio
):
    ldf = loads_df.copy()
    if "Загружение" not in ldf.columns:
        ldf["Загружение"] = "L1"
    ldf["Загружение"] = ldf["Загружение"].astype(str).str.strip()

    n_el = len(elems_df)
    case_forces = {}

    for case_name, sw_flag in [("L1", add_self_weight), ("L2", False), ("L3", False)]:
        sub_loads = ldf[ldf["Загружение"] == case_name]
        if sub_loads.empty and not sw_flag:
            case_forces[case_name] = [0.0] * n_el
        else:
            _, el_res_case = run_fem_analysis(
                nodes_df, elems_df, sub_loads,
                steel_grade, gamma_c, sw_flag, span_m, defl_ratio
            )
            case_forces[case_name] = el_res_case["Усилие N, кН"].astype(float).tolist()

    combos = {}
    for _, rr in rsu_df.dropna(subset=["Сочетание"]).iterrows():
        cname = str(rr["Сочетание"]).strip()
        if not cname:
            continue
        k1 = float(rr.get("k_L1", 0.0) or 0.0)
        k2 = float(rr.get("k_L2", 0.0) or 0.0)
        k3 = float(rr.get("k_L3", 0.0) or 0.0)
        f_comb = [
            k1 * case_forces["L1"][i] + k2 * case_forces["L2"][i] + k3 * case_forces["L3"][i]
            for i in range(n_el)
        ]
        combos[cname] = (rr, f_comb)
    return combos
with st.sidebar:
    st.header("Параметры расчёта (СП 16 / СП 20)")
    preset_choice = st.selectbox(
        "Типовая схема:",
        [
            "Плоская трапецеидальная ферма (Молодечно, L=18 м)",
            "Пространственная 3D-башня (H=4 м)",
        ],
    )
    if st.button("Загрузить выбранную схему", use_container_width=True):
        n_p, e_p, l_p = get_preset_data(preset_choice)
        st.session_state["nodes_df"] = n_p
        st.session_state["elements_df"] = e_p
        st.session_state["loads_df"] = l_p
        st.rerun()

    st.divider()
    steel_grade = st.selectbox("Марка стали (табл. В.5 СП 16):", list(STEEL_GRADES.keys()), index=1)
    gamma_c = st.number_input("Коэф. условий работы γc:", min_value=0.5, max_value=1.2, value=0.95, step=0.05)
    kn_net = st.number_input("Коэф. ослабления нетто An/A:", min_value=0.7, max_value=1.0, value=1.0, step=0.05)
    gamma_u = st.number_input("Коэф. надёжности γu (п. 7.1.2):", min_value=1.0, max_value=1.5, value=1.3, step=0.05)
    muy_mult = st.number_input("Множитель расчётной длины из пл. (μy):", min_value=0.5, max_value=3.0, value=1.0, step=0.1)
    add_self_weight = st.checkbox("Учитывать собственный вес в L1 (γf = 1.05)", value=False)
    span_m = st.number_input("Пролёт конструкции L, м (для 2 ГПС):", min_value=1.0, max_value=150.0, value=18.0, step=1.0)
    defl_ratio = st.number_input("Предельный прогиб L / ... (СП 20):", min_value=100, max_value=600, value=250, step=10)

if "nodes_df" not in st.session_state:
    n0, e0, l0 = get_preset_data("Плоская трапецеидальная ферма (Молодечно, L=18 м)")
    st.session_state["nodes_df"] = n0
    st.session_state["elements_df"] = e0
    st.session_state["loads_df"] = l0

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Геометрия, профили и нагрузки",
    "2. Расчётная схема и усилия",
    "3. Эпюры N, σ и 3D-модель",
    "4. Проверки по СП 16 и Excel",
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Узлы и граничные условия")
        nodes_df = st.data_editor(st.session_state["nodes_df"], num_rows="dynamic", use_container_width=True, key="ed_nodes")
        st.session_state["nodes_df"] = nodes_df
    with c2:
        st.subheader("Узловые нагрузки (L1, L2, L3)")
        loads_df = st.data_editor(st.session_state["loads_df"], num_rows="dynamic", use_container_width=True, key="ed_loads")
        st.session_state["loads_df"] = loads_df

    st.subheader("Стержни и сечения")
    elements_df = st.data_editor(st.session_state["elements_df"], num_rows="dynamic", use_container_width=True, key="ed_elems")
    st.session_state["elements_df"] = elements_df

    st.subheader("Сочетания нагрузок (РСУ) для проверок СП 16.13330")
    st.caption("Автоматический выбор наихудшего сочетания выполняется по отмеченным галочками комбинациям.")
    if "rsu_df" not in st.session_state:
        _rsu_cols = [
            "Сочетание", "k_L1", "k_L2", "k_L3",
            "Прочность и N+M (пп. 7.1.1, 9.1.1)",
            "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)",
            "Гибкость (п. 10.4.1)",
            "Местная уст. стенки/полки (п. 7.3)",
        ]
        st.session_state["rsu_df"] = pd.DataFrame([
            ["L1",       1.0, 0.0, 0.0, True, True, True, True],
            ["L2",       0.0, 1.0, 0.0, True, True, True, True],
            ["L3",       0.0, 0.0, 1.0, True, True, True, True],
            ["L1+L2",    1.0, 1.0, 0.0, True, True, True, True],
            ["L1+L3",    1.0, 0.0, 1.0, True, True, True, True],
            ["L2+L3",    0.0, 1.0, 1.0, True, True, True, True],
            ["L1+L2+L3", 1.0, 1.0, 1.0, True, True, True, True],
        ], columns=_rsu_cols)

    rsu_df = st.data_editor(st.session_state["rsu_df"], num_rows="dynamic", use_container_width=True, key="ed_rsu")
    st.session_state["rsu_df"] = rsu_df

        with st.expander("Справочник доступного сортамента"):
        sort_rows = []
        if isinstance(SORTAMENT, dict):
            for cat_name, profs in SORTAMENT.items():
                if isinstance(profs, pd.DataFrame):
                    for _, r_p in profs.iterrows():
                        sort_rows.append({"Категория": cat_name, "Профиль": r_p.iloc[0], "Параметры": str(list(r_p.iloc[1:]))})
                elif isinstance(profs, dict):
                    for p_name, vals in profs.items():
                        if isinstance(vals, (list, tuple)) and len(vals) >= 2:
                            sort_rows.append({
                                "Категория": cat_name,
                                "Профиль": p_name,
                                "Площадь A, см²": vals[0],
                                "Радиус инерции i_min, см": vals[1],
                                "Масса, кг/м": vals[2] if len(vals) > 2 else round(float(vals[0]) * 0.785, 2),
                            })
                        else:
                            sort_rows.append({"Категория": cat_name, "Профиль": p_name, "Параметры": str(vals)})
        if sort_rows:
            st.dataframe(pd.DataFrame(sort_rows), use_container_width=True, height=250, hide_index=True)
        else:
            st.write(SORTAMENT)

try:
    nodes_res, elems_res = run_fem_analysis(
        nodes_df, elements_df, loads_df,
        steel_grade, gamma_c, add_self_weight, span_m, defl_ratio
    )

    with tab2:
        st.subheader("Плоская расчётная схема конструкции (X–Z) с приложенными нагрузками")
        fig2d_scheme = go.Figure()

        for _, el in elems_res.iterrows():
            p1, p2 = el["_p1"], el["_p2"]
            n_val = float(el["Усилие N, кН"])
            c_line = "#1f77b4" if n_val > 0.05 else ("#d62728" if n_val < -0.05 else "#7f7f7f")
            fig2d_scheme.add_trace(go.Scatter(
                x=[p1[0], p2[0]], y=[p1[2], p2[2]],
                mode="lines",
                line=dict(color=c_line, width=3),
                hoverinfo="text",
                text=f"Стержень {int(el['Стержень'])}: N = {n_val:.2f} кН",
                showlegend=False
            ))
            xm, zm = (p1[0] + p2[0]) / 2.0, (p1[2] + p2[2]) / 2.0
            fig2d_scheme.add_annotation(
                x=xm, y=zm,
                text=f"<b>{int(el['Стержень'])}</b>",
                showarrow=False,
                font=dict(size=10, color=c_line),
                bgcolor="rgba(255,255,255,0.75)"
            )

        x_col_n = "Х, м" if "Х, м" in nodes_df.columns else "X, м"
        node_coords = {}
        for _, nd in nodes_df.iterrows():
            nid = int(nd["Узел"])
            nx0, nz0 = float(nd[x_col_n]), float(nd["Z, м"])
            node_coords[nid] = (nx0, nz0)
            is_sup = bool(nd.get("Опора X", False)) or bool(nd.get("Опора Z", False))
            fig2d_scheme.add_trace(go.Scatter(
                x=[nx0], y=[nz0],
                mode="markers+text",
                marker=dict(
                    size=11 if is_sup else 7,
                    symbol="triangle-up" if is_sup else "circle",
                    color="#d62728" if is_sup else "#111111"
                ),
                text=[f" {nid}"],
                textposition="top right",
                textfont=dict(size=10, color="#111111"),
                showlegend=False
            ))

        case_colors = {"L1": "#1f77b4", "L2": "#ff7f0e", "L3": "#2ca02c"}
        for _, ld in loads_df.iterrows():
            nid = int(ld["Узел"])
            if nid not in node_coords:
                continue
            nx0, nz0 = node_coords[nid]
            fx = float(ld.get("Fx, кН", 0.0) or 0.0)
            fz = float(ld.get("Fz, кН", 0.0) or 0.0)
            l_tag = str(ld.get("Загружение", "L1")).strip()
            c_arr = case_colors.get(l_tag, "purple")

            if abs(fz) > 1e-3:
                dz_arr = 0.65 if fz < 0 else -0.65
                fig2d_scheme.add_annotation(
                    x=nx0, y=nz0, ax=nx0, ay=nz0 + dz_arr,
                    xref="x", yref="y", axref="x", ayref="y",
                    showarrow=True, arrowhead=2, arrowsize=1.3, arrowwidth=2.2,
                    arrowcolor=c_arr
                )
                fig2d_scheme.add_annotation(
                    x=nx0, y=nz0 + dz_arr + (0.14 if dz_arr > 0 else -0.14),
                    text=f"<b>[{l_tag}] Fz={fz:g} кН</b>",
                    showarrow=False,
                    font=dict(size=9, color=c_arr),
                    bgcolor="rgba(255,255,255,0.8)"
                )

            if abs(fx) > 1e-3:
                dx_arr = -0.65 if fx > 0 else 0.65
                fig2d_scheme.add_annotation(
                    x=nx0, y=nz0, ax=nx0 + dx_arr, ay=nz0,
                    xref="x", yref="y", axref="x", ayref="y",
                    showarrow=True, arrowhead=2, arrowsize=1.3, arrowwidth=2.2,
                    arrowcolor=c_arr
                )
                fig2d_scheme.add_annotation(
                    x=nx0 + dx_arr, y=nz0 + 0.16,
                    text=f"<b>[{l_tag}] Fx={fx:g} кН</b>",
                    showarrow=False,
                    font=dict(size=9, color=c_arr),
                    bgcolor="rgba(255,255,255,0.8)"
                )

        fig2d_scheme.update_layout(
            xaxis=dict(title="X, м", showgrid=True, zeroline=False),
            yaxis=dict(title="Z, м", showgrid=True, zeroline=False, scaleanchor="x", scaleratio=1),
            height=480,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white"
        )
        st.plotly_chart(fig2d_scheme, use_container_width=True)
        st.caption("🔵 Синий — растяжение, 🔴 Красный — сжатие, ⚪ Серый — нулевой. Стрелками показаны приложенные нагрузки L1 (синий), L2 (оранжевый), L3 (зелёный).")

        st.subheader("Усилия в стержнях фермы (суммарное загружение)")
        forces_table = pd.DataFrame({
            "№ стержня": elems_res["Стержень"].astype(int),
            "Узел 1": elems_res["Узел 1"].astype(int),
            "Узел 2": elems_res["Узел 2"].astype(int),
            "Группа": elems_res["Группа"],
            "Характер работы": elems_res["Усилие N, кН"].apply(
                lambda n: "🔵 Растяжение" if n > 0.05 else ("🔴 Сжатие" if n < -0.05 else "⚪ Нулевой")
            ),
            "Усилие N, кН": elems_res["Усилие N, кН"].round(2),
        })
        st.dataframe(forces_table, use_container_width=True, hide_index=True)
    with tab3:
        st.subheader("Эпюры продольных усилий N и нормальных напряжений σ")
        fig2d, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8))
        for ax, col_name, title_txt in [
            (ax1, "Усилие N, кН", "Эпюра продольных усилий N, кН"),
            (ax2, "Напряжение σ, МПа", "Эпюра нормальных напряжений σ, МПа"),
        ]:
            max_v = max(1e-3, elems_res[col_name].abs().max())
            scale_ep = 0.6 / max_v
            for _, row in elems_res.iterrows():
                p1, p2 = row["_p1"], row["_p2"]
                x1, y1 = p1[0], p1[2]
                x2, y2 = p2[0], p2[2]
                ax.plot([x1, x2], [y1, y2], "k-", lw=1.5)
                dx, dy = x2 - x1, y2 - y1
                L_2d = math.hypot(dx, dy)
                val = row[col_name]
                if L_2d > 1e-4 and abs(val) > 1e-3:
                    nx, ny = -dy / L_2d, dx / L_2d
                    off_x, off_y = nx * val * scale_ep, ny * val * scale_ep
                    c_ep = "royalblue" if val > 0 else "crimson"
                    ax.fill([x1, x2, x2 + off_x, x1 + off_x], [y1, y2, y2 + off_y, y1 + off_y], color=c_ep, alpha=0.35)
                    t_pos = 0.32 if row.get("Группа") == "Раскос" else 0.50
                    tx = x1 + t_pos * dx + off_x * 0.6
                    ty = y1 + t_pos * dy + off_y * 0.6
                    ax.text(tx, ty, f"{val:.1f}", fontsize=8, ha="center", va="center",
                            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
            ax.set_title(title_txt)
            ax.set_xlabel("X, м")
            ax.set_ylabel("Z, м")
            ax.grid(True, linestyle=":", alpha=0.6)
            ax.axis("equal")

        plt.tight_layout()
        st.pyplot(fig2d)
    with tab4:
        st.subheader("Детальная проверка элементов по СП 16.13330.2017 (изм. №1, 2)")
        Ry_cur = STEEL_GRADES[steel_grade]["Ry"]
        Ru_cur = Ry_cur + 115.0
        gc_cur = gamma_c

        combos_rsu = compute_combo_forces(
            nodes_df, elements_df, loads_df, rsu_df,
            steel_grade, gc_cur, add_self_weight, span_m, defl_ratio
        )

        def eval_element_sp16(N_kn, A_cm2, i_min, b_mm, h_mm, grp, prof, lam_x, lam_y, lefx_cm, lefy_cm):
            An_cm2 = A_cm2 * kn_net
            sig_net = (abs(N_kn) * 10.0) / An_cm2 if An_cm2 > 0 else 0.0

            N_str_y = (An_cm2 * 1e-4) * (Ry_cur * 1e3) * gc_cur
            k_str_y = abs(N_kn) / N_str_y if N_str_y > 0 else 0.0
            calc_str_y = f"|N|/(An·Ry·γc) = {abs(N_kn):.1f}/{N_str_y:.1f} = {k_str_y:.3f}"

            if N_kn > 0.05:
                N_str_u = (An_cm2 * 1e-4) * (Ru_cur * 1e3) * gc_cur / gamma_u
                k_str_u = N_kn / N_str_u if N_str_u > 0 else 0.0
                calc_str_u = f"N·γu/(An·Ru·γc) = {N_kn:.1f}/{N_str_u:.1f} = {k_str_u:.3f}"
            else:
                k_str_u = 0.0
                calc_str_u = "Сжатие (не треб.)"

            N_cap_base = (A_cm2 * 1e-4) * (Ry_cur * 1e3) * gc_cur
            if N_kn < -0.05:
                phi_x = calc_phi_sp(lam_x, Ry_cur)
                phi_y = calc_phi_sp(lam_y, Ry_cur)
                k_stab_x = abs(N_kn) / (phi_x * N_cap_base) if (phi_x * N_cap_base) > 0 else 0.0
                k_stab_y = abs(N_kn) / (phi_y * N_cap_base) if (phi_y * N_cap_base) > 0 else 0.0
                calc_stab_x = f"φx={phi_x:.3f}; {abs(N_kn):.1f}/({phi_x:.3f}·{N_cap_base:.1f}) = {k_stab_x:.3f}"
                calc_stab_y = f"φy={phi_y:.3f}; {abs(N_kn):.1f}/({phi_y:.3f}·{N_cap_base:.1f}) = {k_stab_y:.3f}"
            else:
                k_stab_x = k_stab_y = 0.0
                calc_stab_x = calc_stab_y = "Растяжение (не треб.)"

            alpha_k = max(0.5, min(1.0, max(k_str_y, k_stab_x, k_stab_y)))
            is_chord = ("пояс" in grp.lower() or "опор" in grp.lower())
            if N_kn < -0.05:
                lam_lim = (180.0 - 60.0 * alpha_k) if is_chord else (210.0 - 60.0 * alpha_k)
                ref_tab = "табл. 32"
            else:
                lam_lim = 250.0 if is_chord else 350.0
                ref_tab = "табл. 33"

            lam_max_fact = max(lam_x, lam_y)
            k_lam = lam_max_fact / lam_lim if lam_lim > 0 else 0.0
            k_lam_x = lam_x / lam_lim if lam_lim > 0 else 0.0
            k_lam_y = lam_y / lam_lim if lam_lim > 0 else 0.0
            calc_lam = f"max({lam_x:.1f}; {lam_y:.1f}) / {lam_lim:.1f} ({ref_tab}) = {k_lam:.3f}"
            calc_lam_x = f"λx={lefx_cm:.0f}/{i_min:.2f}={lam_x:.1f} / {lam_lim:.1f} ({ref_tab}) = {k_lam_x:.3f}"
            calc_lam_y = f"λy={lefy_cm:.0f}/{i_min:.2f}={lam_y:.1f} / {lam_lim:.1f} ({ref_tab}) = {k_lam_y:.3f}"

            if N_kn < -0.05:
                triplet = re.search(r"(\d+(?:[.,]\d+)?)\s*[xXхХ]\s*(\d+(?:[.,]\d+)?)\s*[xXхХ]\s*(\d+(?:[.,]\d+)?)", prof)
                if triplet:
                    h_real = float(triplet.group(1).replace(",", "."))
                    b_real = float(triplet.group(2).replace(",", "."))
                    t_real = float(triplet.group(3).replace(",", "."))
                else:
                    h_real = h_mm if h_mm > 0 else 100.0
                    b_real = b_mm if b_mm > 0 else 100.0
                    t_real = max(2.0, (A_cm2 * 100.0) / max(1.0, 2.0 * (b_real + h_real)))

                r_bend = 2.0 * t_real if t_real <= 6.0 else (2.5 * t_real if t_real <= 10.0 else 3.0 * t_real)
                h_ef_w = max(1.0, h_real - 2.0 * r_bend)
                b_ef_f = max(1.0, b_real - 2.0 * r_bend)
                sqrt_ry_e = math.sqrt(Ry_cur / 206000.0)
                lam_bar_col = max(lam_x, lam_y) * sqrt_ry_e
                lam_uw = (1.0 + 0.20 * lam_bar_col) if lam_bar_col <= 0.8 else ((1.2 + 0.35 * lam_bar_col) if lam_bar_col <= 4.0 else 2.6)
                lam_uf = lam_uw
                lam_w = (h_ef_w / t_real) * sqrt_ry_e
                lam_f = (b_ef_f / t_real) * sqrt_ry_e
                k_loc_w = lam_w / lam_uw
                k_loc_f = lam_f / lam_uf
                k_loc = max(k_loc_w, k_loc_f)
                calc_loc = f"λw={lam_w:.2f}/λuw={lam_uw:.2f} = {k_loc:.3f}"
                calc_loc_w = f"λw={lam_w:.2f} / λuw={lam_uw:.2f} = {k_loc_w:.3f}"
                calc_loc_f = f"λf={lam_f:.2f} / λuf={lam_uf:.2f} = {k_loc_f:.3f}"
            else:
                k_loc = k_loc_w = k_loc_f = 0.0
                calc_loc = calc_loc_w = calc_loc_f = "Растяжение (не треб.)"

            k_nm = k_str_y
            calc_nm = f"{k_str_y:.3f} + 0.000 + 0.000 = {k_nm:.3f}"

            return {
                "N_kn": N_kn, "sig_net": sig_net,
                "k_str_y": k_str_y, "calc_str_y": calc_str_y,
                "k_str_u": k_str_u, "calc_str_u": calc_str_u,
                "k_stab_x": k_stab_x, "calc_stab_x": calc_stab_x,
                "k_stab_y": k_stab_y, "calc_stab_y": calc_stab_y,
                "lam_lim": lam_lim,
                "k_lam": k_lam, "calc_lam": calc_lam,
                "k_lam_x": k_lam_x, "calc_lam_x": calc_lam_x,
                "k_lam_y": k_lam_y, "calc_lam_y": calc_lam_y,
                "k_loc": k_loc, "calc_loc": calc_loc,
                "k_loc_w": k_loc_w, "calc_loc_w": calc_loc_w,
                "k_loc_f": k_loc_f, "calc_loc_f": calc_loc_f,
                "k_nm": k_nm, "calc_nm": calc_nm,
            }
        detailed_rows = []
        for idx, row in elems_res.iterrows():
            st_num = int(row["Стержень"])
            grp = str(row.get("Группа", "Раскос"))
            prof = str(row.get("Профиль", ""))
            L_m = float(row.get("Длина L, м", math.dist(row["_p1"], row["_p2"])))
            A_cm2, i_min, _ = get_section_properties(elements_df.iloc[idx]["Категория"], prof)
            b_mm = h_mm = 100.0
            _tr = re.search(r"(\d+(?:[.,]\d+)?)\s*[xXхХ]\s*(\d+(?:[.,]\d+)?)\s*[xXхХ]\s*(\d+(?:[.,]\d+)?)", prof)
            if _tr:
                h_mm = float(_tr.group(1).replace(",", "."))
                b_mm = float(_tr.group(2).replace(",", "."))

            mux = 0.8 if grp in ("Раскос", "Стойка") else 1.0
            muy = (0.8 if grp in ("Раскос", "Стойка") else 1.0) * muy_mult
            lefx_cm = mux * L_m * 100.0
            lefy_cm = muy * L_m * 100.0
            lam_x = lefx_cm / i_min if i_min > 0 else 0.0
            lam_y = lefy_cm / i_min if i_min > 0 else 0.0

            base_res = eval_element_sp16(
                float(row["Усилие N, кН"]), A_cm2, i_min, b_mm, h_mm, grp, prof, lam_x, lam_y, lefx_cm, lefy_cm
            )

            checks_map = [
                ("str_y", "k_str_y", "calc_str_y", "Прочность и N+M (пп. 7.1.1, 9.1.1)"),
                ("str_u", "k_str_u", "calc_str_u", "Прочность и N+M (пп. 7.1.1, 9.1.1)"),
                ("stab_x", "k_stab_x", "calc_stab_x", "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)"),
                ("stab_y", "k_stab_y", "calc_stab_y", "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)"),
                ("lam", "k_lam", "calc_lam", "Гибкость (п. 10.4.1)"),
                ("lam_x", "k_lam_x", "calc_lam_x", "Гибкость (п. 10.4.1)"),
                ("lam_y", "k_lam_y", "calc_lam_y", "Гибкость (п. 10.4.1)"),
                ("loc", "k_loc", "calc_loc", "Местная уст. стенки/полки (п. 7.3)"),
                ("loc_w", "k_loc_w", "calc_loc_w", "Местная уст. стенки/полки (п. 7.3)"),
                ("loc_f", "k_loc_f", "calc_loc_f", "Местная уст. стенки/полки (п. 7.3)"),
                ("nm", "k_nm", "calc_nm", "Прочность и N+M (пп. 7.1.1, 9.1.1)"),
            ]

            best_for = {
                key: (base_res[k_col], base_res[c_col], "Базовое", base_res["N_kn"], base_res["sig_net"], base_res["lam_lim"])
                for key, k_col, c_col, _ in checks_map
            }

            if combos_rsu:
                for key, k_col, c_col, rsu_flag in checks_map:
                    best_val = -1.0
                    for cname, (rr, f_comb) in combos_rsu.items():
                        if not bool(rr.get(rsu_flag, True)):
                            continue
                        c_res = eval_element_sp16(
                            f_comb[idx], A_cm2, i_min, b_mm, h_mm, grp, prof, lam_x, lam_y, lefx_cm, lefy_cm
                        )
                        if c_res[k_col] > best_val:
                            best_val = c_res[k_col]
                            best_for[key] = (
                                c_res[k_col], c_res[c_col], cname, c_res["N_kn"], c_res["sig_net"], c_res["lam_lim"]
                            )

            governing_key = max(best_for.keys(), key=lambda k: best_for[k][0])
            k_max_all = best_for[governing_key][0]
            gov_combo = best_for[governing_key][2]
            gov_N = best_for[governing_key][3]
            gov_sig = best_for[governing_key][4]
            gov_lam_lim = best_for["lam"][5]
            verdict = "✅ Проходит" if k_max_all <= 1.0 else "❌ Не проходит (> 1.0)"

            detailed_rows.append({
                "№ ст.": st_num,
                "Группа (табл. 31 СП 16)": grp,
                "Профиль": prof,
                "Усилие N (опред.), кН": round(gov_N, 2),
                "Напряжение σ, МПа": round(gov_sig, 1),
                "Расчёт прочности (п. 7.1.1, ф. (5) СП 16)": best_for["str_y"][1],
                "К_исп прочн. (п. 7.1.1)": round(best_for["str_y"][0], 3),
                "РСУ (п. 7.1.1)": best_for["str_y"][2],
                "Расчёт по Ru (п. 7.1.2, ф. (6) СП 16)": best_for["str_u"][1],
                "К_исп по Ru (п. 7.1.2)": round(best_for["str_u"][0], 3),
                "РСУ (п. 7.1.2)": best_for["str_u"][2],
                "Устойчивость в пл. X (п. 7.1.3, ф. (7), табл. 31а)": best_for["stab_x"][1],
                "К_исп уст. X (п. 7.1.3)": round(best_for["stab_x"][0], 3),
                "РСУ уст. X": best_for["stab_x"][2],
                "Устойчивость из пл. Y (п. 7.1.3, ф. (7), табл. 31б)": best_for["stab_y"][1],
                "К_исп уст. Y (п. 7.1.3)": round(best_for["stab_y"][0], 3),
                "РСУ уст. Y": best_for["stab_y"][2],
                "Гибкость λx / λy": f"{lam_x:.1f} / {lam_y:.1f}",
                "Пред. гибкость λ_пред (п. 10.4.1, табл. 32–33)": round(gov_lam_lim, 1),
                "Расчёт гибкости (п. 10.4.1 СП 16)": best_for["lam"][1],
                "К_исп гибк. (п. 10.4.1)": round(best_for["lam"][0], 3),
                "РСУ гибк. (п. 10.4.1)": best_for["lam"][2],
                "Местная уст. стенки (п. 7.3.1–7.3.6 СП 16)": best_for["loc"][1],
                "К_исп мест. уст. (п. 7.3)": round(best_for["loc"][0], 3),
                "РСУ мест. уст. (п. 7.3)": best_for["loc"][2],
                "Прочность при совместном действии N и M без учета пластики (п. 9.1.1)": best_for["nm"][1],
                "К_исп (п. 9.1.1)": round(best_for["nm"][0], 3),
                "РСУ (п. 9.1.1)": best_for["nm"][2],
                "Устойчивость при сжатии в плоскости XOY (XOU) (пп. 7.1.3, 7.2.2)": best_for["stab_x"][1],
                "К_исп XOY (пп. 7.1.3, 7.2.2)": round(best_for["stab_x"][0], 3),
                "РСУ XOY": best_for["stab_x"][2],
                "Устойчивость при сжатии в плоскости XOZ (XOV) (пп. 7.1.3, 7.2.2)": best_for["stab_y"][1],
                "К_исп XOZ (пп. 7.1.3, 7.2.2)": round(best_for["stab_y"][0], 3),
                "РСУ XOZ": best_for["stab_y"][2],
                "Предельная гибкость в плоскости XOY (п. 10.4.1)": best_for["lam_x"][1],
                "К_исп гибк. XOY (п. 10.4.1)": round(best_for["lam_x"][0], 3),
                "РСУ гибк. XOY": best_for["lam_x"][2],
                "Предельная гибкость в плоскости XOZ (п. 10.4.1)": best_for["lam_y"][1],
                "К_исп гибк. XOZ (п. 10.4.1)": round(best_for["lam_y"][0], 3),
                "РСУ гибк. XOZ": best_for["lam_y"][2],
                "Предельная гибкость стенки из условия местной устойчивости (пп. 7.3.2, 7.3.11, 8.5.1–8.5.8, 9.4.2, 9.4.3, 9.4.9)": best_for["loc_w"][1],
                "К_исп стенка (пп. 7.3.2, 7.3.11, 8.5.1–8.5.8, 9.4.2, 9.4.3, 9.4.9)": round(best_for["loc_w"][0], 3),
                "РСУ стенка": best_for["loc_w"][2],
                "Предельная гибкость свеса полки (поясного листа) из условия местной устойчивости (пп. 7.3.8, 7.3.11, 8.5.18, 9.4.7, 9.4.9)": best_for["loc_f"][1],
                "К_исп полка (пп. 7.3.8, 7.3.11, 8.5.18, 9.4.7, 9.4.9)": round(best_for["loc_f"][0], 3),
                "РСУ полка": best_for["loc_f"][2],
                "Определяющий К_исп": round(k_max_all, 3),
                "Определяющее РСУ": gov_combo,
                "Заключение по СП 16.13330.2017 (изм. №1, 2)": verdict,
            })

        det_df = pd.DataFrame(detailed_rows)
        st.dataframe(det_df, use_container_width=True, hide_index=True)

        st.subheader("Перемещения узлов (2 ГПС, раздел 15 СП 20.13330) и опорные реакции")
        st.dataframe(nodes_res, use_container_width=True, hide_index=True)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            det_df.to_excel(writer, sheet_name="Проверки_СП16_Подробно", index=False)
            nodes_res.to_excel(writer, sheet_name="Узлы_и_Реакции_2ГПС", index=False)
            st.session_state["nodes_df"].to_excel(writer, sheet_name="Узлы", index=False)
            st.session_state["elements_df"].to_excel(writer, sheet_name="Стержни", index=False)
            st.session_state["loads_df"].to_excel(writer, sheet_name="Нагрузки", index=False)
        st.download_button(
            label="📥 Скачать полную ведомость проверок СП 16.13330 в Excel (.xlsx)",
            data=buf.getvalue(),
            file_name="Ведомость_проверок_СП16_ферма.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

except Exception as err:
    st.error(f"Ошибка расчета: {err}")
