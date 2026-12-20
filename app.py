import io
import math
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from sortament_db import get_full_sortament

st.set_page_config(page_title="3D/2D Расчёт фермы МКЭ + СП 16.13330", layout="wide")
st.title("Расчёт фермы МКЭ с проверками по 1 и 2 ГПС (СП 16.13330 / СП 20.13330)")

@st.cache_data
def load_sortament():
    return get_full_sortament()

SORTAMENT = load_sortament()

STEEL_GRADES = {
    "С245 (Ry = 240 МПа)": {"Ry": 240.0, "E": 206000.0},
    "С255 (Ry = 245 МПа)": {"Ry": 245.0, "E": 206000.0},
    "С345 (Ry = 320 МПа)": {"Ry": 320.0, "E": 206000.0},
    "С355 (Ry = 345 МПа)": {"Ry": 345.0, "E": 206000.0},
    "С390 (Ry = 380 МПа)": {"Ry": 380.0, "E": 206000.0},
}

def get_preset_data(preset_name):
    if preset_name == "Плоская трапецеидальная ферма (Молодечно, L=12 м)":
        nodes = pd.DataFrame([
            {"Узел": 0, "X, м": 0.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": True,  "Опора Y": True, "Опора Z": True},
            {"Узел": 1, "X, м": 3.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 2, "X, м": 6.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 3, "X, м": 9.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 4, "X, м": 12.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 5, "X, м": 15.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 6, "X, м": 18.0,  "Y, м": 0.0, "Z, м": 0.0, "Опора X": False, "Опора Y": True, "Опора Z": True},
            {"Узел": 7, "X, м": 0.0,  "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 8, "X, м": 3.0,  "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 9, "X, м": 6.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 10, "X, м": 9.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 11, "X, м": 12.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 12, "X, м": 15.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
            {"Узел": 13, "X, м": 18.0, "Y, м": 0.0, "Z, м": 3.0, "Опора X": False, "Опора Y": True, "Опора Z": False},
        ])
        cat_sq = "Трубы квадратные (ГОСТ 30245)"
        elements = pd.DataFrame([
            {"Стержень": 1,  "Узел 1": 0, "Узел 2": 1, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 2,  "Узел 1": 1, "Узел 2": 2, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 3,  "Узел 1": 2, "Узел 2": 3, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 4,  "Узел 1": 3, "Узел 2": 4, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 5,  "Узел 1": 4, "Узел 2": 5, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 6,  "Узел 1": 5, "Узел 2": 6, "Группа": "Нижний пояс",  "Категория": cat_sq, "Профиль": "120x120x4", "μ_ef": 1.0},
            {"Стержень": 7,  "Узел 1": 7, "Узел 2": 8, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 8,  "Узел 1": 8, "Узел 2": 9, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 9,  "Узел 1": 9, "Узел 2": 10, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 10,  "Узел 1": 10, "Узел 2": 11, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 11,  "Узел 1": 11, "Узел 2": 12, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 12,  "Узел 1": 12, "Узел 2": 13, "Группа": "Верхний пояс", "Категория": cat_sq, "Профиль": "140x140x5", "μ_ef": 1.0},
            {"Стержень": 13,  "Узел 1": 0, "Узел 2": 7, "Группа": "Опорная стойка","Категория": cat_sq, "Профиль": "100x100x4", "μ_ef": 0.8},
            {"Стержень": 14, "Узел 1": 1, "Узел 2": 8, "Группа": "Стойка",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 15, "Узел 1": 2, "Узел 2": 9, "Группа": "Стойка",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 16, "Узел 1": 3, "Узел 2": 10, "Группа": "Стойка",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 17, "Узел 1": 4, "Узел 2": 11, "Группа": "Стойка",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 18, "Узел 1": 5, "Узел 2": 12, "Группа": "Стойка",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 19,  "Узел 1": 6, "Узел 2": 13, "Группа": "Опорная стойка","Категория": cat_sq, "Профиль": "100x100x4", "μ_ef": 0.8},
            {"Стержень": 20, "Узел 1": 0, "Узел 2": 8, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 21, "Узел 1": 1, "Узел 2": 7, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 22, "Узел 1": 1, "Узел 2": 9, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 23, "Узел 1": 2, "Узел 2": 8, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 24, "Узел 1": 2, "Узел 2": 10, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 25, "Узел 1": 3, "Узел 2": 9, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 26, "Узел 1": 3, "Узел 2": 11, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 27, "Узел 1": 4, "Узел 2": 10, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 28, "Узел 1": 4, "Узел 2": 12, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 29, "Узел 1": 5, "Узел 2": 11, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 30, "Узел 1": 5, "Узел 2": 13, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
            {"Стержень": 31, "Узел 1": 6, "Узел 2": 12, "Группа": "Раскос",       "Категория": cat_sq, "Профиль": "80x80x3",   "μ_ef": 0.8},
        ])
        loads = pd.DataFrame([
            {"Узел": 8, "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 9, "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 10, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 11, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 12, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 1, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -98.10},
            {"Узел": 1, "Fx, кН": 0.0,  "Fy, кН": 49.05, "Fz, кН": 0.0},
        ])
        return nodes, elements, loads
    else:
        nodes = pd.DataFrame([
            {"Узел": 0, "X, м": 0.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": True,  "Опора Y": True,  "Опора Z": True},
            {"Узел": 1, "X, м": 3.0, "Y, м": 0.0, "Z, м": 0.0, "Опора X": True,  "Опора Y": True,  "Опора Z": True},
            {"Узел": 2, "X, м": 3.0, "Y, м": 3.0, "Z, м": 0.0, "Опора X": True,  "Опора Y": True,  "Опора Z": True},
            {"Узел": 3, "X, м": 0.0, "Y, м": 3.0, "Z, м": 0.0, "Опора X": True,  "Опора Y": True,  "Опора Z": True},
            {"Узел": 4, "X, м": 0.5, "Y, м": 0.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 5, "X, м": 2.5, "Y, м": 0.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 6, "X, м": 2.5, "Y, м": 2.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
            {"Узел": 7, "X, м": 0.5, "Y, м": 2.5, "Z, м": 4.0, "Опора X": False, "Опора Y": False, "Опора Z": False},
        ])
        cat_rd = "Трубы электросварные круглые (ГОСТ 10704)"
        elements = pd.DataFrame([
            {"Стержень": 1,  "Узел 1": 0, "Узел 2": 4, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 2,  "Узел 1": 1, "Узел 2": 5, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 3,  "Узел 1": 2, "Узел 2": 6, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 4,  "Узел 1": 3, "Узел 2": 7, "Группа": "Пояс башни", "Категория": cat_rd, "Профиль": "108x4", "μ_ef": 1.0},
            {"Стержень": 5,  "Узел 1": 4, "Узел 2": 5, "Группа": "Распорка",   "Категория": cat_rd, "Профиль": "76x3",  "μ_ef": 1.0},
            {"Стержень": 6,  "Узел 1": 5, "Узел 2": 6, "Группа": "Распорка",   "Категория": cat_rd, "Профиль": "76x3",  "μ_ef": 1.0},
            {"Стержень": 7,  "Узел 1": 6, "Узел 2": 7, "Группа": "Распорка",   "Категория": cat_rd, "Профиль": "76x3",  "μ_ef": 1.0},
            {"Стержень": 8,  "Узел 1": 7, "Узел 2": 4, "Группа": "Распорка",   "Категория": cat_rd, "Профиль": "76x3",  "μ_ef": 1.0},
            {"Стержень": 9,  "Узел 1": 0, "Узел 2": 5, "Группа": "Раскос",     "Категория": cat_rd, "Профиль": "60x3",  "μ_ef": 0.9},
            {"Стержень": 10, "Узел 1": 1, "Узел 2": 6, "Группа": "Раскос",     "Категория": cat_rd, "Профиль": "60x3",  "μ_ef": 0.9},
            {"Стержень": 11, "Узел 1": 2, "Узел 2": 7, "Группа": "Раскос",     "Категория": cat_rd, "Профиль": "60x3",  "μ_ef": 0.9},
            {"Стержень": 12, "Узел 1": 3, "Узел 2": 4, "Группа": "Раскос",     "Категория": cat_rd, "Профиль": "60x3",  "μ_ef": 0.9},
            {"Стержень": 13, "Узел 1": 4, "Узел 2": 6, "Группа": "Связь",      "Категория": cat_rd, "Профиль": "60x3",  "μ_ef": 0.9},
        ])
        loads = pd.DataFrame([
            {"Узел": 8, "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 9, "Fx, кН": 0.0, "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 10, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 11, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 12, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -9.81},
            {"Узел": 1, "Fx, кН": 0.0,  "Fy, кН": 0.0, "Fz, кН": -98.10},
            {"Узел": 1, "Fx, кН": 0.0,  "Fy, кН": 49.05, "Fz, кН": 0.0},
        ])
        return nodes, elements, loads

def get_section_properties(category, profile):
    """Безопасный поиск характеристик сечения в SORTAMENT (поддержка dict и DataFrame)."""
    if isinstance(SORTAMENT, dict):
        # Вариант 1: SORTAMENT — словарь {категория: {профиль: (A, b, h, i_min)}}
        if category in SORTAMENT and isinstance(SORTAMENT[category], dict) and profile in SORTAMENT[category]:
            vals = SORTAMENT[category][profile]
            A_cm2 = float(vals[0])
            i_min_cm = float(vals[-1])
            return A_cm2, i_min_cm, A_cm2 * 0.785
        # Вариант 2: SORTAMENT — плоский словарь {полное_название_профиля: (A, b, h, i_min)}
        for k, vals in SORTAMENT.items():
            if str(profile) in str(k) and isinstance(vals, (tuple, list)):
                A_cm2 = float(vals[0])
                i_min_cm = float(vals[-1])
                return A_cm2, i_min_cm, A_cm2 * 0.785
        return 10.0, 2.0, 7.85

    df = SORTAMENT
    cat_col = "Категория" if "Категория" in df.columns else df.columns[0]
    prof_col = "Профиль" if "Профиль" in df.columns else df.columns[1]
    sub = df[(df[cat_col] == category) & (df[prof_col] == profile)]
    if sub.empty:
        sub = df[df[prof_col] == profile]
    if sub.empty:
        return 10.0, 2.0, 7.85
    row = sub.iloc[0]
    A_cm2 = float(row.get("A, см2", row.get("A_cm2", 10.0)))
    i_min_cm = float(row.get("i_min, см", row.get("i_min_cm", 2.0)))
    mass = float(row.get("Масса, кг/м", row.get("mass_kg_m", A_cm2 * 0.785)))
    return A_cm2, i_min_cm, mass


def calc_phi_buckling(lam, Ry, E):
    if lam <= 0.01:
        return 1.0
    lam_bar = lam * math.sqrt(Ry / E)
    if lam_bar <= 0.4:
        return 1.0
    alpha, beta = 0.04, 0.09
    delta = 9.87 * (1.0 - alpha + beta * lam_bar) + lam_bar**2
    disc = delta**2 - 39.48 * (lam_bar**2)
    phi = 0.5 * (delta - math.sqrt(max(0.0, disc))) / (lam_bar**2)
    return min(1.0, max(0.01, phi))
def run_fem_analysis(nodes_df, elements_df, loads_df, steel_grade, gamma_c, add_self_weight, span_m, defl_ratio):
    Ry = STEEL_GRADES[steel_grade]["Ry"]
    E = STEEL_GRADES[steel_grade]["E"]

    node_ids = nodes_df["Узел"].astype(int).tolist()
    idx_map = {nid: idx for idx, nid in enumerate(node_ids)}
    n_nodes = len(node_ids)
    n_dof = n_nodes * 3

    K = np.zeros((n_dof, n_dof), dtype=float)
    F = np.zeros(n_dof, dtype=float)

    for _, r in loads_df.iterrows():
        nid = int(r["Узел"])
        if nid in idx_map:
            i = idx_map[nid]
            F[3*i + 0] += float(r["Fx, кН"]) * 1000.0
            F[3*i + 1] += float(r["Fy, кН"]) * 1000.0
            F[3*i + 2] += float(r["Fz, кН"]) * 1000.0

    elem_list = []
    for _, r in elements_df.iterrows():
        eid = int(r["Стержень"])
        n1, n2 = int(r["Узел 1"]), int(r["Узел 2"])
        if n1 not in idx_map or n2 not in idx_map:
            raise ValueError(f"Стержень {eid}: не найден узел {n1} или {n2}.")
        i1, i2 = idx_map[n1], idx_map[n2]
        p1 = nodes_df.iloc[i1][["X, м", "Y, м", "Z, м"]].values.astype(float)
        p2 = nodes_df.iloc[i2][["X, м", "Y, м", "Z, м"]].values.astype(float)
        vec = p2 - p1
        L = float(np.linalg.norm(vec))
        if L < 1e-6:
            raise ValueError(f"Стержень {eid} имеет нулевую длину.")
        cx, cy, cz = vec / L

        A_cm2, i_min_cm, mass_kg_m = get_section_properties(r["Категория"], r["Профиль"])
        A_mm2 = A_cm2 * 100.0
        L_mm = L * 1000.0

        if add_self_weight:
            w_N = mass_kg_m * L * 9.81 * 1.05
            F[3*i1 + 2] -= 0.5 * w_N
            F[3*i2 + 2] -= 0.5 * w_N

        k_el = (E * A_mm2) / L_mm
        T = np.array([
            [cx*cx, cx*cy, cx*cz],
            [cy*cx, cy*cy, cy*cz],
            [cz*cx, cz*cy, cz*cz]
        ])
        ke = k_el * np.block([[T, -T], [-T, T]])
        dofs = [3*i1, 3*i1+1, 3*i1+2, 3*i2, 3*i2+1, 3*i2+2]
        for a, da in enumerate(dofs):
            for b, db in enumerate(dofs):
                K[da, db] += ke[a, b]

        elem_list.append({
            "eid": eid, "n1": n1, "n2": n2, "i1": i1, "i2": i2,
            "p1": p1, "p2": p2, "L": L, "cx": cx, "cy": cy, "cz": cz,
            "group": r["Группа"], "cat": r["Категория"], "prof": r["Профиль"],
            "mu_ef": float(r["μ_ef"]), "A_cm2": A_cm2, "A_mm2": A_mm2,
            "i_min_cm": i_min_cm, "mass_kg_m": mass_kg_m
        })

    # Граничные условия (опоры)
    fixed_dofs = []
    for i, r in nodes_df.iterrows():
        if bool(r["Опора X"]): fixed_dofs.append(3*i + 0)
        if bool(r["Опора Y"]): fixed_dofs.append(3*i + 1)
        if bool(r["Опора Z"]): fixed_dofs.append(3*i + 2)

    free_dofs = [d for d in range(n_dof) if d not in fixed_dofs]
    if not free_dofs:
        raise ValueError("Все узлы закреплены!")

    K_ff = K[np.ix_(free_dofs, free_dofs)]
    F_f = F[free_dofs]

    try:
        U_f = np.linalg.solve(K_ff, F_f)
    except np.linalg.LinAlgError:
        raise ValueError("Система геометрически изменяема (матрица жесткости вырождена). Проверьте связи и опоры!")

    U = np.zeros(n_dof, dtype=float)
    U[free_dofs] = U_f
    R_vec = K @ U - F  # Опорные реакции (Н)

    # Таблица узлов и перемещений (2 ГПС по СП 20.13330)
    f_lim_mm = (span_m * 1000.0) / defl_ratio
    node_res = []
    for i, r in nodes_df.iterrows():
        ux, uy, uz = U[3*i], U[3*i+1], U[3*i+2]
        u_tot = math.sqrt(ux**2 + uy**2 + uz**2)
        node_res.append({
            "Узел": int(r["Узел"]),
            "X, м": r["X, м"], "Y, м": r["Y, м"], "Z, м": r["Z, м"],
            "ΔX, мм": round(ux, 3), "ΔY, мм": round(uy, 3), "ΔZ, мм": round(uz, 3),
            "Полный прогиб, мм": round(u_tot, 3),
            "Допуск [f], мм": round(f_lim_mm, 2),
            "2 ГПС (Прогиб)": "✅ Норма" if abs(uz) <= f_lim_mm else "❌ Превышен",
            "Rx, кН": round(R_vec[3*i]/1000.0, 2) if r["Опора X"] else 0.0,
            "Ry, кН": round(R_vec[3*i+1]/1000.0, 2) if r["Опора Y"] else 0.0,
            "Rz, кН": round(R_vec[3*i+2]/1000.0, 2) if r["Опора Z"] else 0.0,
        })
    nodes_out_df = pd.DataFrame(node_res)

    # Таблица стержней и проверки 1 ГПС по СП 16.13330
    elem_res = []
    for el in elem_list:
        i1, i2 = el["i1"], el["i2"]
        u1 = U[3*i1:3*i1+3]
        u2 = U[3*i2:3*i2+3]
        du = float(np.dot(u2 - u1, np.array([el["cx"], el["cy"], el["cz"]])))
        N_N = (E * el["A_mm2"] / (el["L"] * 1000.0)) * du
        N_kN = N_N / 1000.0
        sigma_MPa = N_N / el["A_mm2"]

        l_ef_cm = el["mu_ef"] * el["L"] * 100.0
        lam = l_ef_cm / el["i_min_cm"]

        if N_N >= 0:  # Растяжение
            work_type = "Растяжение"
            lam_lim = 400.0
            phi = 1.0
            k_strength = abs(sigma_MPa) / (Ry * gamma_c)
            k_stab = 0.0
        else:         # Сжатие
            work_type = "Сжатие"
            lam_lim = 180.0 - 60.0 * 0.5  # ориентировочно 150 для элементов ферм
            phi = calc_phi_buckling(lam, Ry, E)
            k_strength = abs(sigma_MPa) / (Ry * gamma_c)
            k_stab = abs(sigma_MPa) / (phi * Ry * gamma_c)

        k_slend = lam / lam_lim
        k_max = max(k_strength, k_stab)
        status = "✅ Проходит" if (k_max <= 1.0 and k_slend <= 1.0) else "❌ Не проходит"

        elem_res.append({
            "Стержень": el["eid"], "Узел 1": el["n1"], "Узел 2": el["n2"],
            "Группа": el["group"], "Профиль": el["prof"],
            "Длина L, м": round(el["L"], 3),
            "Масса, кг": round(el["mass_kg_m"] * el["L"], 2),
            "Усилие N, кН": round(N_kN, 2),
            "Работа": work_type,
            "Напряжение σ, МПа": round(sigma_MPa, 2),
            "Гибкость λ": round(lam, 1),
            "Кисп (Прочность)": round(k_strength, 3),
            "Кисп (Устойчивость)": round(k_stab, 3),
            "Кисп (Гибкость)": round(k_slend, 3),
            "Статус 1 ГПС": status,
            "_p1": el["p1"], "_p2": el["p2"], "_u1": u1, "_u2": u2
        })
    elems_out_df = pd.DataFrame(elem_res)
    return nodes_out_df, elems_out_df
# =====================================================================
# ИНТЕРФЕЙС ПРИЛОЖЕНИЯ (SIDEBAR + ВКЛАДКИ)
# =====================================================================
with st.sidebar:
    st.header("1. Исходные данные")
    preset = st.selectbox(
        "Выберите шаблон конструкции:",
        ["Плоская трапецеидальная ферма (Молодечно, L=12 м)", "Пространственная башня / ячейка 3D"]
    )
    if "nodes_df" not in st.session_state or st.session_state.get("current_preset") != preset:
        n_df, e_df, l_df = get_preset_data(preset)
        st.session_state["nodes_df"] = n_df
        st.session_state["elements_df"] = e_df
        st.session_state["loads_df"] = l_df
        st.session_state["current_preset"] = preset

    st.subheader("Загрузка из Excel (.xlsx)")
    uploaded_xlsx = st.file_uploader("Загрузить файл с листами: Узлы, Стержни, Нагрузки", type=["xlsx"])
    if uploaded_xlsx is not None:
        try:
            xls = pd.ExcelFile(uploaded_xlsx)
            if "Узлы" in xls.sheet_names:
                st.session_state["nodes_df"] = pd.read_excel(xls, "Узлы")
            if "Стержни" in xls.sheet_names:
                st.session_state["elements_df"] = pd.read_excel(xls, "Стержни")
            if "Нагрузки" in xls.sheet_names:
                st.session_state["loads_df"] = pd.read_excel(xls, "Нагрузки")
            st.success("Данные из Excel успешно загружены!")
        except Exception as e:
            st.error(f"Ошибка чтения Excel: {e}")

    st.header("2. Параметры норм (СП 16 / СП 20)")
    steel_grade = st.selectbox("Марка стали:", list(STEEL_GRADES.keys()), index=0)
    gamma_c = st.number_input("Коэффициент условий работы γc:", min_value=0.5, max_value=1.2, value=1.0, step=0.05)
    add_self_weight = st.checkbox("Учитывать собственный вес стержней (γf = 1.05)", value=True)
    span_m = st.number_input("Расчетный пролет L, м (для проверки прогиба):", min_value=1.0, max_value=200.0, value=12.0, step=1.0)
    defl_ratio = st.number_input("Предельный прогиб L / ... (СП 20.13330):", min_value=50, max_value=1000, value=250, step=10)
    deform_scale = st.slider("Масштаб деформированной схемы (3D):", min_value=1, max_value=500, value=50)

tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Редактор геометрии и нагрузок",
    "🧊 Модель и усилия",
    "📐 2D-эпюры усилий и напряжений",
    "📊 Ведомость проверок (1 и 2 ГПС)"
])

with tab1:
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.subheader("Узлы и опоры")
        nodes_df = st.data_editor(
            st.session_state["nodes_df"],
            num_rows="dynamic",
            use_container_width=True,
            key="editor_nodes"
        )
        st.subheader("Узловые нагрузки (кН)")
        _base_loads = st.session_state["loads_df"].copy()
        if "Загружение" not in _base_loads.columns:
            _base_loads["Загружение"] = "L1"
        loads_df = st.data_editor(
            _base_loads,
            num_rows="dynamic",
            use_container_width=True,
            key="ed_loads",
            column_config={
                "Загружение": st.column_config.SelectboxColumn(
                    "Загружение",
                    options=["L1", "L2", "L3"],
                    default="L1",
                    required=True,
                ),
            },
        )

    st.subheader("Сочетания нагрузок (РСУ) для проверок СП 16.13330")
    st.caption(
        "Если в таблице нагрузок нет столбца 'Загружение', все нагрузки относятся к L1. "
        "Для каждой проверки берётся максимум K_исп среди отмеченных сочетаний."
    )
    if "rsu_df" not in st.session_state:
        st.session_state["rsu_df"] = pd.DataFrame([
            {
                "Сочетание": "L1 (постоянная)",
                "k_L1": 1.0,
                "k_L2": 0.0,
                "k_L3": 0.0,
                "Прочность и N+M (пп. 7.1.1, 9.1.1)": True,
                "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)": True,
                "Гибкость (п. 10.4.1)": True,
                "Местная уст. стенки/полки (п. 7.3)": True,
            },
            {
                "Сочетание": "L1+L2",
                "k_L1": 1.0,
                "k_L2": 1.0,
                "k_L3": 0.0,
                "Прочность и N+M (пп. 7.1.1, 9.1.1)": True,
                "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)": True,
                "Гибкость (п. 10.4.1)": False,
                "Местная уст. стенки/полки (п. 7.3)": True,
            },
            {
                "Сочетание": "L1+L3",
                "k_L1": 1.0,
                "k_L2": 0.0,
                "k_L3": 1.0,
                "Прочность и N+M (пп. 7.1.1, 9.1.1)": True,
                "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)": True,
                "Гибкость (п. 10.4.1)": True,
                "Местная уст. стенки/полки (п. 7.3)": True,
            },
            {
                "Сочетание": "L2+L3",
                 "k_L1": 0.0,
                 "k_L2": 1.0,
                 "k_L3": 1.0,
                 "Прочность и N+M (пп. 7.1.1, 9.1.1)": True,
                 "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)": True,
                 "Гибкость (п. 10.4.1)": True,
                 "Местная уст. стенки/полки (п. 7.3)": True,
            },
            {
                "Сочетание": "L1+L2+L3",
                "k_L1": 1.0,
                "k_L2": 1.0,
                "k_L3": 1.0,
                "Прочность и N+M (пп. 7.1.1, 9.1.1)": True,
                "Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)": True,
                "Гибкость (п. 10.4.1)": True,
                "Местная уст. стенки/полки (п. 7.3)": True,
            },
    rsu_df = st.data_editor(
        st.session_state["rsu_df"],
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="ed_rsu_table",
    )
    

    with c2:
        st.subheader("Стержни и профили")
        elements_df = st.data_editor(
            st.session_state["elements_df"],
            num_rows="dynamic",
            use_container_width=True,
            key="editor_elements"
        )
        with st.expander("📋 Справочник доступного сортамента"):
            sort_rows = [
                {
                    "Профиль": k,
                    "A, см²": v[0],
                    "b, мм": v[1],
                    "h, мм": v[2],
                    "i_min, см": v[3],
                }
                for k, v in SORTAMENT.items()
                if isinstance(v, (tuple, list)) and len(v) >= 4
            ]
            st.dataframe(pd.DataFrame(sort_rows), use_container_width=True, height=280, hide_index=True)

def compute_combo_forces(
    nodes_df, elems_df, loads_df, rsu_df,
    steel_grade, gamma_c, add_self_weight, span_m, defl_ratio
):
    """Считает усилия N (кН) по каждому загружению L1/L2/L3 и формирует РСУ."""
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

def pick_worst_check_by_rsu(elem_idx, N_ref, k_str_ref, k_stab_ref, k_lam_ref, k_loc_ref, combos):
    """Выбирает наихудший K_исп и имя сочетания [L1+L3] по каждой группе проверок ferma-mke."""
    best = {
        "str": (0.0, "—"),
        "stab": (0.0, "—"),
        "lam": (0.0, "—"),
        "loc": (0.0, "—"),
    }
    denom = abs(N_ref) if abs(N_ref) > 1e-6 else 1.0
    for cname, (rr, f_comb) in combos.items():
        N_kn = f_comb[elem_idx]
        ratio = abs(N_kn) / denom if abs(N_ref) > 1e-6 else 1.0
        k_str_c = k_str_ref * ratio
        k_stab_c = k_stab_ref * ratio if N_kn < -0.05 else 0.0
        k_lam_c = k_lam_ref
        k_loc_c = k_loc_ref * ratio if N_kn < -0.05 else 0.0

        if bool(rr.get("Прочность и N+M (пп. 7.1.1, 9.1.1)", True)) and k_str_c >= best["str"][0]:
            best["str"] = (k_str_c, cname)
        if bool(rr.get("Устойчивость XOY/XOZ (пп. 7.1.3, 7.2.2)", True)) and k_stab_c >= best["stab"][0]:
            best["stab"] = (k_stab_c, cname)
        if bool(rr.get("Гибкость (п. 10.4.1)", True)) and k_lam_c >= best["lam"][0]:
            best["lam"] = (k_lam_c, cname)
        if bool(rr.get("Местная уст. стенки/полки (п. 7.3)", True)) and k_loc_c >= best["loc"][0]:
            best["loc"] = (k_loc_c, cname)
    return best

try:
    nodes_res, elems_res = run_fem_analysis(
        nodes_df,
        elements_df,
        loads_df,

        steel_grade, gamma_c, add_self_weight, span_m, defl_ratio
    )
    with tab2:
        st.subheader("Плоская расчётная схема конструкции (X–Z)")
        fig2d_scheme = go.Figure()

        for _, row in elems_res.iterrows():
            p1, p2 = row["_p1"], row["_p2"]
            N_val = row["Усилие N, кН"]
            st_num = int(row["Стержень"])
            color = "royalblue" if N_val > 0.05 else ("crimson" if N_val < -0.05 else "gray")

            fig2d_scheme.add_trace(go.Scatter(
                x=[p1[0], p2[0]],
                y=[p1[2], p2[2]],
                mode="lines",
                line=dict(color=color, width=3.5),
                name=f"Стержень {st_num}: N = {N_val:.2f} кН",
                hoverinfo="name",
                showlegend=False
            ))

            # На схеме оставляем только номер стержня (без значения усилия)
            t_pos = 0.32 if row.get("Группа") == "Раскос" else 0.50
            tx = p1[0] + t_pos * (p2[0] - p1[0])
            tz = p1[2] + t_pos * (p2[2] - p1[2])
            fig2d_scheme.add_annotation(
                x=tx, y=tz,
                text=f"<b>{st_num}</b>",
                showarrow=False,
                font=dict(size=10, color=color),
                bgcolor="rgba(255, 255, 255, 0.85)",
                borderpad=1.5
            )

        fig2d_scheme.add_trace(go.Scatter(
            x=nodes_res["X, м"],
            y=nodes_res["Z, м"],
            mode="markers+text",
            text=nodes_res["Узел"].astype(int).astype(str),
            textposition="top center",
            textfont=dict(size=11, color="black"),
            marker=dict(size=7, color="black"),
            name="Узлы",
            hoverinfo="text",
            showlegend=False
        ))

        for _, n_in in nodes_df.iterrows():
            ox, oz = float(n_in["X, м"]), float(n_in["Z, м"])
            if bool(n_in.get("Опора X", False)) and bool(n_in.get("Опора Z", False)):
                fig2d_scheme.add_trace(go.Scatter(
                    x=[ox], y=[oz - 0.14], mode="markers",
                    marker=dict(symbol="triangle-up", size=14, color="crimson"),
                    hoverinfo="skip", showlegend=False
                ))
            elif bool(n_in.get("Опора Z", False)):
                fig2d_scheme.add_trace(go.Scatter(
                    x=[ox], y=[oz - 0.14], mode="markers",
                    marker=dict(symbol="triangle-up", size=14, color="darkorange"),
                    hoverinfo="skip", showlegend=False
                ))

            # Отрисовка приложенных нагрузок на схеме (X-Z)
    node_coords = {
        int(r["Узел"]): (float(r["Х, м"]), float(r["Z, м"]))
        for _, r in nodes_df.iterrows()
    }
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
                x=nx0, y=nz0,
                ax=nx0, ay=nz0 + dz_arr,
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
                x=nx0, y=nz0,
                ax=nx0 + dx_arr, ay=nz0,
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
            height=460,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white"
        )
        st.plotly_chart(fig2d_scheme, use_container_width=True, key="flat_scheme_only_tab2")
        st.caption("🔵 Синий — растяжение, 🔴 Красный — сжатие, ⚪ Серый — нулевой стержень. Цифрами показаны номера узлов (чёрным) и стержней (цветные).")

        # Таблица усилий по стержням прямо под схемой
        st.subheader("Усилия в стержнях фермы")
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
        idx_a, idx_b = 0, 2
        lbl_a, lbl_b = "X, м", "Z, м"
        fig2d, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(11, 16))

        for ax, col_name, title_txt in [
            (ax1, "Усилие N, кН", "Эпюра продольных усилий N, кН"),
            (ax2, "Напряжение σ, МПа", "Эпюра нормальных напряжений σ, МПа")
        ]:
            max_v = max(1e-3, elems_res[col_name].abs().max())
            scale_ep = 0.6 / max_v
            for _, row in elems_res.iterrows():
                p1, p2 = row["_p1"], row["_p2"]
                x1, y1 = p1[idx_a], p1[idx_b]
                x2, y2 = p2[idx_a], p2[idx_b]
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
            ax.set_xlabel(lbl_a)
            ax.set_ylabel(lbl_b)
            ax.grid(True, linestyle=":", alpha=0.6)
            ax.axis("equal")

        disp_cols = [c for c in nodes_res.columns if "мм" in str(c)]
        col_x, col_z = disp_cols[0], disp_cols[2]

        for ax_d, disp_col, title_d in [
            (ax3, col_x, f"Эпюра горизонтальных перемещений по оси X ({col_x})"),
            (ax4, col_z, f"Эпюра вертикальных прогибов по оси Z ({col_z})"),
        ]:
            max_d = max(1e-6, max(nodes_res[col_x].abs().max(), nodes_res[col_z].abs().max()))
            scale_d = 0.8 / (max_d / 1000.0)

            for _, row in elems_res.iterrows():
                n1_r = nodes_res[nodes_res["Узел"] == row["Узел 1"]].iloc[0]
                n2_r = nodes_res[nodes_res["Узел"] == row["Узел 2"]].iloc[0]
                x1, z1 = n1_r["X, м"], n1_r["Z, м"]
                x2, z2 = n2_r["X, м"], n2_r["Z, м"]
                ax_d.plot([x1, x2], [z1, z2], color="gray", linestyle="--", lw=1.0, alpha=0.6)
                dx1, dz1 = (n1_r[col_x] / 1000.0) * scale_d, (n1_r[col_z] / 1000.0) * scale_d
                dx2, dz2 = (n2_r[col_x] / 1000.0) * scale_d, (n2_r[col_z] / 1000.0) * scale_d
                ax_d.plot([x1 + dx1, x2 + dx2], [z1 + dz1, z2 + dz2], color="darkorange", lw=2.2)

            for _, nrow in nodes_res.iterrows():
                nx0, nz0 = nrow["X, м"], nrow["Z, м"]
                ddx, ddz = (nrow[col_x] / 1000.0) * scale_d, (nrow[col_z] / 1000.0) * scale_d
                ax_d.plot(nx0 + ddx, nz0 + ddz, "o", color="darkorange", markersize=4)
                val_disp = nrow[disp_col]
                if abs(val_disp) > 0.05:
                    ax_d.text(nx0 + ddx, nz0 + ddz - 0.18, f"{val_disp:.2f}", fontsize=8, color="darkred", ha="center",
                              bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75))

            ax_d.set_title(f"{title_d} (масштаб ×{int(scale_d)})")
            ax_d.set_xlabel(lbl_a)
            ax_d.set_ylabel(lbl_b)
            ax_d.grid(True, linestyle=":", alpha=0.6)
            ax_d.axis("equal")

        plt.tight_layout()
        st.pyplot(fig2d)

    with tab4:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Общая масса стали", f"{elems_res['Масса, кг'].sum():.1f} кг")
        m2.metric("Макс. сжатие", f"{elems_res['Усилие N, кН'].min():.2f} кН")
        m3.metric("Макс. растяжение", f"{elems_res['Усилие N, кН'].max():.2f} кН")
        disp_z_col = [c for c in nodes_res.columns if "мм" in str(c)][2]
        m4.metric("Макс. прогиб |ΔZ|", f"{nodes_res[disp_z_col].abs().max():.2f} мм")

        st.subheader("Полная ведомость проверок стержней плоской фермы по СП 16.13330.2017")
        c_p1, c_p2, c_p3 = st.columns(3)
        with c_p1:
            kn_net = st.number_input("Коэф. ослабления нетто An/A (п. 7.1.1):", 0.70, 1.00, 1.00, 0.05)
        with c_p2:
            muy_mult = st.number_input("Множитель расчётной длины из плоскости (к L):", 0.5, 3.0, 1.0, 0.5)
        with c_p3:
            gc_cur = st.number_input("Коэф. условий работы γc (табл. 1 СП 16):", 0.70, 1.10, 1.00, 0.05)

        st_key = next((v for v in locals().values() if isinstance(v, str) and v in STEEL_GRADES), list(STEEL_GRADES.keys())[0])
        Ry_cur = float(STEEL_GRADES[st_key]["Ry"])
        Ru_cur = float(STEEL_GRADES[st_key].get("Ru", Ry_cur * 1.45))
        gamma_u = 1.30




        def calc_phi_sp(lam_val, ry_val):
            if lam_val <= 1e-6:
                return 1.0
            lb = lam_val * math.sqrt(ry_val / 206000.0)
            if lb <= 0.4:
                return 1.0
            dlt = 9.87 * (1.0 - 0.04 + 0.09 * lb) + lb ** 2
            return min(1.0, max(0.05, 0.5 * (dlt - math.sqrt(max(0.0, dlt ** 2 - 39.48 * lb ** 2))) / (lb ** 2)))

        detailed_rows = []
        _prof_list = elems_res["Профиль"].astype(str).tolist() if "Профиль" in elems_res.columns else []
        combos_rsu = compute_combo_forces(
            nodes_df,
            st.session_state["elements_df"],
            loads_df,
            _prof_list,
            rsu_df,
            add_sw=bool(locals().get("add_sw", False)),
            base_forces=elems_res["Усилие N, кН"].tolist(),
        )
        for idx, row in elems_res.iterrows():
            st_num = int(row["Стержень"])
            grp = str(row.get("Группа", "Раскос"))
            prof = str(row.get("Профиль", ""))
            L_m = float(row.get("Длина L, м", math.dist(row["_p1"], row["_p2"])))
            N_kn = float(row["Усилие N, кН"])
            sig_mpa = abs(float(row["Напряжение σ, МПа"]))

            # Извлекаем геометрические характеристики из сортамента
            nums_p = []
            p_vals = SORTAMENT.get(prof, None)
            if p_vals is None:
                for _k, _v in SORTAMENT.items():
                    if isinstance(_v, dict):
                        for _sk, _sv in _v.items():
                            if str(_sk) in prof or f"{_k}: {_sk}" == prof:
                                p_vals = _sv
                                break
                    elif str(_k) == prof:
                        p_vals = _v
                    if p_vals is not None:
                        break
            if isinstance(p_vals, (tuple, list)):
                for _x in p_vals:
                    try:
                        nums_p.append(float(_x))
                    except (ValueError, TypeError):
                        pass

            import re as _re_g
            _tr = _re_g.search(r"(\d+(?:[.,]\d+)?)\s*[xXхХ×]\s*(\d+(?:[.,]\d+)?)\s*[xXхХ×]\s*(\d+(?:[.,]\d+)?)", prof)
            if len(nums_p) >= 2 and nums_p[0] > 0 and nums_p[-1] > 0:
                A_cm2 = nums_p[0]
                i_min = nums_p[-1]
                b_mm = nums_p[1] if len(nums_p) >= 3 else 100.0
                h_mm = nums_p[2] if len(nums_p) >= 4 else b_mm
            elif _tr:
                h_mm = float(_tr.group(1).replace(",", "."))
                b_mm = float(_tr.group(2).replace(",", "."))
                _t_mm = float(_tr.group(3).replace(",", "."))
                _b_in = max(0.0, b_mm - 2.0 * _t_mm)
                _h_in = max(0.0, h_mm - 2.0 * _t_mm)
                A_cm2 = (b_mm * h_mm - _b_in * _h_in) / 100.0
                _ix_cm4 = (b_mm * (h_mm ** 3) - _b_in * (_h_in ** 3)) / 120000.0
                _iy_cm4 = (h_mm * (b_mm ** 3) - _h_in * (_b_in ** 3)) / 120000.0
                i_min = math.sqrt(min(_ix_cm4, _iy_cm4) / max(1e-6, A_cm2))
            else:
                A_cm2 = round((abs(N_kn) * 10.0) / sig_mpa, 2) if sig_mpa > 1e-3 else 10.0
                i_min = round(math.sqrt(A_cm2) * 0.65, 2)
                b_mm, h_mm = 100.0, 100.0
            i_x = i_y = i_min


            # Расчётные длины по табл. 31 СП 16.13330
            mux = 0.8 if grp in ("Раскос", "Стойка") else 1.0
            muy = (0.8 if grp in ("Раскос", "Стойка") else 1.0) * muy_mult
            lefx_cm = mux * L_m * 100.0
            lefy_cm = muy * L_m * 100.0
            i_x = i_y = i_min
            lam_x = lefx_cm / i_x if i_x > 0 else 0.0
            lam_y = lefy_cm / i_y if i_y > 0 else 0.0
            lam_max_fact = max(lam_x, lam_y)

            # 1. Прочность по текучести (п. 7.1.1, ф. (5) СП 16.13330)
            An_cm2 = A_cm2 * kn_net
            sig_net = (abs(N_kn) * 10.0) / An_cm2 if An_cm2 > 0 else 0.0
            N_str_y = (An_cm2 * 1e-4) * (Ry_cur * 1e3) * gc_cur
            k_str_y = abs(N_kn) / N_str_y if N_str_y > 0 else 0.0
            calc_str_y = f"|N|/(An·Ry·γc) = {abs(N_kn):.1f}/{N_str_y:.1f} = {k_str_y:.3f}"

            # 2. Прочность по временному сопротивлению (п. 7.1.2, ф. (6) СП 16.13330 — при растяжении)
            if N_kn > 0.05:
                N_str_u = (An_cm2 * 1e-4) * (Ru_cur * 1e3) * gc_cur / gamma_u
                k_str_u = N_kn / N_str_u if N_str_u > 0 else 0.0
                calc_str_u = f"N·γu/(An·Ru·γc) = {N_kn:.1f}/{N_str_u:.1f} = {k_str_u:.3f}"
            else:
                k_str_u = 0.0
                calc_str_u = "Сжатие (не треб.)"

            # 3 и 4. Устойчивость в плоскости X и из плоскости Y (п. 7.1.3, ф. (7), табл. 31 СП 16.13330)
            if N_kn < -0.05:
                phi_x = calc_phi_sp(lam_x, Ry_cur)
                phi_y = calc_phi_sp(lam_y, Ry_cur)
                N_cap_base = (A_cm2 * 1e-4) * (Ry_cur * 1e3) * gc_cur
                k_stab_x = abs(N_kn) / (phi_x * N_cap_base) if (phi_x * N_cap_base) > 0 else 0.0
                k_stab_y = abs(N_kn) / (phi_y * N_cap_base) if (phi_y * N_cap_base) > 0 else 0.0
                calc_stab_x = f"φx={phi_x:.3f}; {abs(N_kn):.1f}/({phi_x:.3f}·{N_cap_base:.1f}) = {k_stab_x:.3f}"
                calc_stab_y = f"φy={phi_y:.3f}; {abs(N_kn):.1f}/({phi_y:.3f}·{N_cap_base:.1f}) = {k_stab_y:.3f}"
            else:
                phi_x = phi_y = 1.0
                k_stab_x = k_stab_y = 0.0
                calc_stab_x = "Растяжение (не треб.)"
                calc_stab_y = "Растяжение (не треб.)"

                        # 5. Предельная гибкость (общая + раздельно XOY и XOZ, п. 10.4.1, табл. 32 и 33 СП 16.13330)
            alpha_k = max(0.5, min(1.0, max(k_str_y, k_stab_x, k_stab_y)))
            if N_kn < -0.05:
                lam_lim = (180.0 - 60.0 * alpha_k) if ("пояс" in grp.lower() or "опор" in grp.lower()) else (210.0 - 60.0 * alpha_k)
                ref_tab = "табл. 32"
            else:
                lam_lim = 250.0 if ("пояс" in grp.lower() or "опор" in grp.lower()) else 350.0
                ref_tab = "табл. 33"
            k_lam = lam_max_fact / lam_lim if lam_lim > 0 else 0.0
            calc_lam = f"max({lam_x:.1f}; {lam_y:.1f}) / {lam_lim:.1f} ({ref_tab}) = {k_lam:.3f}"
            k_lam_x = lam_x / lam_lim if lam_lim > 0 else 0.0
            k_lam_y = lam_y / lam_lim if lam_lim > 0 else 0.0
            calc_lam_x = f"λx={lefx_cm:.0f}/{i_min:.2f}={lam_x:.1f} / {lam_lim:.1f} ({ref_tab}) = {k_lam_x:.3f}"
            calc_lam_y = f"λy={lefy_cm:.0f}/{i_min:.2f}={lam_y:.1f} / {lam_lim:.1f} ({ref_tab}) = {k_lam_y:.3f}"

            # 6. Местная устойчивость стенки и полки (исходная п. 7.3.1–7.3.6 + раздельная по SCAD)
            if N_kn < -0.05:
                import re
                triplet = re.search(r"(\d+(?:[.,]\d+)?)\s*[xXхХ×]\s*(\d+(?:[.,]\d+)?)\s*[xXхХ×]\s*(\d+(?:[.,]\d+)?)", prof)
                if triplet:
                    h_real = float(triplet.group(1).replace(",", "."))
                    b_real = float(triplet.group(2).replace(",", "."))
                    t_real = float(triplet.group(3).replace(",", "."))
                else:
                    h_real = h_mm if h_mm > 0 else 100.0
                    b_real = b_mm if b_mm > 0 else 100.0
                    t_real = max(2.0, (A_cm2 * 100.0) / max(1.0, 2.0 * (b_real + h_real)))

                if t_real <= 6.0:
                    r_bend = 2.0 * t_real
                elif t_real <= 10.0:
                    r_bend = 2.5 * t_real
                else:
                    r_bend = 3.0 * t_real

                h_ef_w = max(1.0, h_real - 2.0 * r_bend)
                b_ef_f = max(1.0, b_real - 2.0 * r_bend)
                sqrt_ry_e = math.sqrt(Ry_cur / 206000.0)
                lam_bar_col = max(lam_x, lam_y) * sqrt_ry_e

                if lam_bar_col <= 0.8:
                    lam_uw = 1.0 + 0.20 * lam_bar_col
                elif lam_bar_col <= 4.0:
                    lam_uw = 1.2 + 0.35 * lam_bar_col
                else:
                    lam_uw = 2.6
                lam_uf = lam_uw

                lam_w = (h_ef_w / t_real) * sqrt_ry_e
                lam_f = (b_ef_f / t_real) * sqrt_ry_e
                k_loc_w = lam_w / lam_uw
                k_loc_f = lam_f / lam_uf
                k_loc = max(k_loc_w, k_loc_f)
                calc_loc = f"λ̄w={lam_w:.2f} / λ̄uw={lam_uw:.2f} = {k_loc:.3f}"
                calc_loc_w = f"λ̄w={lam_w:.2f} / λ̄uw={lam_uw:.2f} = {k_loc_w:.3f}"
                calc_loc_f = f"λ̄f={lam_f:.2f} / λ̄uf={lam_uf:.2f} = {k_loc_f:.3f}"
            else:
                k_loc = 0.0
                k_loc_w = 0.0
                k_loc_f = 0.0
                calc_loc = "Растяжение (не треб.)"
                calc_loc_w = "Растяжение (не треб.)"
                calc_loc_f = "Растяжение (не треб.)"

            # 7. Совместное действие N и изгибающих моментов без учета пластики (п. 9.1.1; в шарнирной ферме Mx = My = 0)
            Mx_knm = float(row.get("Момент Mx, кН·м", 0.0))
            My_knm = float(row.get("Момент My, кН·м", 0.0))
            Wx_cm3 = max(1e-3, (A_cm2 * max(1.0, h_mm / 10.0)) / 3.0)
            Wy_cm3 = max(1e-3, (A_cm2 * max(1.0, b_mm / 10.0)) / 3.0)
            k_nm_x = (abs(Mx_knm) * 1e3) / (Wx_cm3 * Ry_cur * gc_cur)
            k_nm_y = (abs(My_knm) * 1e3) / (Wy_cm3 * Ry_cur * gc_cur)
            k_nm = k_str_y + k_nm_x + k_nm_y
            calc_nm = f"{k_str_y:.3f} + {k_nm_x:.3f} + {k_nm_y:.3f} (Mx={Mx_knm:.2f}, My={My_knm:.2f}) = {k_nm:.3f}"

            k_max_all = max(k_nm, k_str_y, k_str_u, k_stab_x, k_stab_y, k_lam, k_lam_x, k_lam_y, k_loc, k_loc_w, k_loc_f)
            verdict = "✅ Проходит" if k_max_all <= 1.0 else "❌ Не проходит (> 1.0)"
            worst_rsu = pick_worst_check_by_rsu(
                idx,
                N_kn,
                k_str_y,
                max(k_stab_x, k_stab_y),
                max(k_lam_x, k_lam_y),
                max(k_loc_w, k_loc_f),
                combos_rsu,
            )
            detailed_rows.append({
                "№ ст.": st_num,
                "Группа (табл. 31 СП 16)": grp,
                "Профиль": prof,
                "Усилие N, кН": round(N_kn, 2),
                "Напряжение σ, МПа": round(sig_net, 1),
                "Расчёт прочности (п. 7.1.1, ф. (5) СП 16)": calc_str_y,
                "K_исп прочн. (п. 7.1.1)": round(k_str_y, 3),
                "Расчёт по Ru (п. 7.1.2, ф. (6) СП 16)": calc_str_u,
                "K_исп по Ru (п. 7.1.2)": round(k_str_u, 3),
                "Устойчивость в пл. X (п. 7.1.3, ф. (7), табл. 31а)": calc_stab_x,
                "K_исп уст. X (п. 7.1.3)": round(k_stab_x, 3),
                "Устойчивость из пл. Y (п. 7.1.3, ф. (7), табл. 31б)": calc_stab_y,
                "K_исп уст. Y (п. 7.1.3)": round(k_stab_y, 3),
                "Гибкость λx / λy": f"{lam_x:.1f} / {lam_y:.1f}",
                "Пред. гибкость λ_пред (п. 10.4.1, табл. 32–33)": round(lam_lim, 1),
                "Расчёт гибкости (п. 10.4.1 СП 16)": calc_lam,
                "K_исп гибк. (п. 10.4.1)": round(k_lam, 3),
                "Местная уст. стенки (п. 7.3.1–7.3.6 СП 16)": calc_loc,
                "K_исп мест. уст. (п. 7.3)": round(k_loc, 3),
                "Прочность при совместном действии N и M без учета пластики (п. 9.1.1)": calc_nm,
                "K_исп (п. 9.1.1)": round(k_nm, 3),
                "Устойчивость при сжатии в плоскости XOY (XOU) (пп. 7.1.3, 7.2.2)": calc_stab_x,
                "K_исп XOY (пп. 7.1.3, 7.2.2)": round(k_stab_x, 3),
                "Устойчивость при сжатии в плоскости XOZ (XOV) (пп. 7.1.3, 7.2.2)": calc_stab_y,
                "K_исп XOZ (пп. 7.1.3, 7.2.2)": round(k_stab_y, 3),
                "Предельная гибкость в плоскости XOY (п. 10.4.1)": calc_lam_x,
                "K_исп гибк. XOY (п. 10.4.1)": round(k_lam_x, 3),
                "Предельная гибкость в плоскости XOZ (п. 10.4.1)": calc_lam_y,
                "K_исп гибк. XOZ (п. 10.4.1)": round(k_lam_y, 3),
                "Предельная гибкость стенки из условия местной устойчивости (пп. 7.3.2, 7.3.11, 8.5.1–8.5.8, 9.4.2, 9.4.3, 9.4.9)": calc_loc_w,
                "K_исп стенка (пп. 7.3.2, 7.3.11, 8.5.1–8.5.8, 9.4.2, 9.4.3, 9.4.9)": round(k_loc_w, 3),
                "Предельная гибкость свеса полки (поясного листа) из условия местной устойчивости (пп. 7.3.8, 7.3.11, 8.5.18, 9.4.7, 9.4.9)": calc_loc_f,
                "K_исп полка (пп. 7.3.8, 7.3.11, 8.5.18, 9.4.7, 9.4.9)": round(k_loc_f, 3),
                "Определяющий K_исп": round(k_max_all, 3),
                "РСУ Прочность и N+M": f"{worst_rsu['str'][0]:.3f} [{worst_rsu['str'][1]}]",
                "РСУ Устойчивость XOY/XOZ": f"{worst_rsu['stab'][0]:.3f} [{worst_rsu['stab'][1]}]",
                "РСУ Гибкость": f"{worst_rsu['lam'][0]:.3f} [{worst_rsu['lam'][1]}]",
                "РСУ Местная уст. стенки/полки": f"{worst_rsu['loc'][0]:.3f} [{worst_rsu['loc'][1]}]",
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

