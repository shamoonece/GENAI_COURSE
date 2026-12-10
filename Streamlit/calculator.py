"""
calculator_app.py
-----------------
A modern, good-looking calculator built with Streamlit.

Run:
    pip install streamlit
    streamlit run calculator_app.py
"""

import ast
import math
import operator

import streamlit as st

st.set_page_config(page_title="Calculator", page_icon="🧮", layout="centered")

# --------------------------------------------------------------------------
# Safe expression evaluator (no eval())
# --------------------------------------------------------------------------
BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
FUNCS = {"sqrt": math.sqrt, "log": math.log10, "ln": math.log}
CONSTS = {"pi": math.pi, "e": math.e}


def safe_eval(expr: str):
    expr = (
        expr.replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("^", "**")
        .replace("%", "/100")
        .replace("π", "pi")
        .replace("√", "sqrt")
    )
    tree = ast.parse(expr, mode="eval")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in CONSTS:
            return CONSTS[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            left, right = _eval(node.left), _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large")
            return BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
            return UNARY_OPS[type(node.op)](_eval(node.operand))
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in FUNCS
            and len(node.args) == 1
        ):
            return FUNCS[node.func.id](_eval(node.args[0]))
        raise ValueError("Invalid expression")

    return _eval(tree)


def fmt(value) -> str:
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.10g}"
    return str(value)


# --------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------
if "expr" not in st.session_state:
    st.session_state.expr = ""
    st.session_state.error = False
    st.session_state.history = []

OPERATORS = "+−×÷^"


def press(label: str):
    s = st.session_state
    s.error = False

    if label == "C":
        s.expr = ""
    elif label == "⌫":
        s.expr = s.expr[:-1]
    elif label == "=":
        if not s.expr:
            return
        try:
            result = fmt(safe_eval(s.expr))
            s.history.insert(0, f"{s.expr} = {result}")
            s.expr = result
        except Exception:
            s.error = True
    elif label == "±":
        if s.expr.startswith("−(") and s.expr.endswith(")"):
            s.expr = s.expr[2:-1]
        elif s.expr:
            s.expr = f"−({s.expr})"
    elif label == "1/x":
        if s.expr:
            s.expr = f"1÷({s.expr})"
    elif label == "x²":
        s.expr += "^2"
    elif label in ("√", "log", "ln"):
        s.expr += f"{label}("
    elif label in OPERATORS:
        if s.expr and s.expr[-1] in OPERATORS:
            s.expr = s.expr[:-1] + label      # replace the previous operator
        elif s.expr or label == "−":
            s.expr += label
    else:
        s.expr += label


def live_preview() -> str:
    s = st.session_state
    if s.error:
        return "Error"
    if not s.expr:
        return "0"
    try:
        return fmt(safe_eval(s.expr))
    except Exception:
        return ""


# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
st.markdown(
    """
<style>
.stApp {
    background: radial-gradient(circle at 20% 10%, #2b2f4a 0%, #14151f 55%, #0b0c12 100%);
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 420px; padding-top: 2.5rem; }

h1.title {
    text-align: center; color: #e8e9f3; font-weight: 700;
    letter-spacing: .5px; margin-bottom: .2rem; font-size: 1.7rem;
}
p.sub { text-align: center; color: #8b8fa8; margin-top: 0; font-size: .85rem; }

.display {
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.10);
    border-radius: 22px;
    padding: 18px 22px;
    margin: 12px 0 18px 0;
    text-align: right;
    backdrop-filter: blur(10px);
    box-shadow: 0 10px 30px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.08);
}
.display .expr {
    color: #9aa0c0; font-size: 1.1rem; min-height: 1.6rem;
    word-break: break-all; font-family: 'Segoe UI', sans-serif;
}
.display .result {
    color: #ffffff; font-size: 2.6rem; font-weight: 600; min-height: 3.4rem;
    line-height: 3.4rem; overflow-x: auto; white-space: nowrap;
    font-family: 'Segoe UI', sans-serif;
}
.display .result.err { color: #ff6b6b; }

/* all buttons */
div.stButton > button {
    width: 100%;
    height: 3.6rem;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,.08);
    background: rgba(255,255,255,.07);
    color: #f1f2fa;
    font-size: 1.25rem;
    font-weight: 500;
    transition: transform .08s ease, background .15s ease, box-shadow .15s ease;
    box-shadow: 0 4px 10px rgba(0,0,0,.25);
}
div.stButton > button:hover {
    background: rgba(255,255,255,.15);
    border-color: rgba(255,255,255,.25);
    color: #fff;
}
div.stButton > button:active { transform: scale(.94); }

/* operators */
[class*="st-key-op_"] button {
    background: linear-gradient(145deg, #ff9f43, #ff7f11) !important;
    color: #fff !important; border: none !important; font-weight: 600 !important;
}
/* clear / backspace / sign / percent */
[class*="st-key-fn_"] button {
    background: rgba(165,170,200,.28) !important;
    color: #fff !important;
}
/* scientific keys */
[class*="st-key-sci_"] button {
    background: rgba(110,120,255,.20) !important;
    color: #c9ceff !important; font-size: 1.05rem !important; height: 3rem !important;
}
/* equals */
[class*="st-key-eq_"] button {
    background: linear-gradient(145deg, #4cd964, #1fa84a) !important;
    color: #fff !important; border: none !important; font-weight: 700 !important;
    box-shadow: 0 6px 16px rgba(46,204,113,.35) !important;
}

section[data-testid="stSidebar"] { background: #10111a; }
.hist {
    color: #c9cbe0; font-family: 'Consolas', monospace; font-size: .9rem;
    padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,.07);
}
</style>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# UI
# --------------------------------------------------------------------------
st.markdown('<h1 class="title">🧮 Calculator</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub">Simple. Smooth. Accurate.</p>', unsafe_allow_html=True)

scientific = st.toggle("Scientific mode", value=False)

expr_html = st.session_state.expr or "&nbsp;"
preview = live_preview()
err_cls = " err" if st.session_state.error else ""
st.markdown(
    f"""
<div class="display">
  <div class="expr">{expr_html}</div>
  <div class="result{err_cls}">{preview}</div>
</div>
""",
    unsafe_allow_html=True,
)

SCI_ROWS = [
    ["(", ")", "^", "√"],
    ["π", "log", "ln", "x²"],
]

MAIN_ROWS = [
    [("C", "fn"), ("⌫", "fn"), ("%", "fn"), ("÷", "op")],
    [("7", "num"), ("8", "num"), ("9", "num"), ("×", "op")],
    [("4", "num"), ("5", "num"), ("6", "num"), ("−", "op")],
    [("1", "num"), ("2", "num"), ("3", "num"), ("+", "op")],
    [("±", "fn"), ("0", "num"), (".", "num"), ("=", "eq")],
]


def render_row(items, prefix):
    cols = st.columns(len(items), gap="small")
    for i, (col, (label, kind)) in enumerate(zip(cols, items)):
        with col:
            st.button(
                label,
                key=f"{kind}_{prefix}_{i}",
                on_click=press,
                args=(label,),
            )


if scientific:
    for r, row in enumerate(SCI_ROWS):
        render_row([(lbl, "sci") for lbl in row], f"s{r}")

for r, row in enumerate(MAIN_ROWS):
    render_row(row, f"m{r}")

# --------------------------------------------------------------------------
# History
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("🕘 History")
    if st.session_state.history:
        for item in st.session_state.history[:15]:
            st.markdown(f'<div class="hist">{item}</div>', unsafe_allow_html=True)
        if st.button("Clear history"):
            st.session_state.history = []
            st.rerun()
    else:
        st.caption("No calculations yet.")
