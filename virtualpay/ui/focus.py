import json

import streamlit as st


def focus_first_field(scope: str) -> None:
    """Focus the first control for the current view when that view changes."""
    if st.session_state.get("_autofocus_scope_v2") == scope:
        return
    st.session_state._autofocus_scope_v2 = scope

    expected_label = _first_field_label(scope)
    if expected_label is None:
        return

    st.html(
        f"""
        <script>
        (() => {{
          const expectedLabel = {json.dumps(expected_label)};
          const normalize = value => (value || "").replace(/\\s+/g, " ").trim().toLocaleLowerCase();
          let attempts = 0;
          const focusFirst = () => {{
            const candidates = Array.from(document.querySelectorAll(
              '[data-testid="stMain"] input:not([type="hidden"]):not([disabled]),' +
              '[data-testid="stMain"] textarea:not([disabled]),' +
              '[data-testid="stMain"] [role="combobox"],' +
              '[data-testid="stMain"] [role="radio"]'
            ));
            const field = candidates.find(candidate => {{
              const widget = candidate.closest('[data-testid="stTextInput"], [data-testid="stNumberInput"], [data-testid="stSelectbox"], [data-testid="stRadio"]');
              const label = widget?.querySelector('[data-testid="stWidgetLabel"]')?.innerText || candidate.getAttribute("aria-label");
              return normalize(label) === normalize(expectedLabel);
            }});
            if (!field) return false;
            field.focus({{ preventScroll: true }});
            return document.activeElement === field;
          }};
          const timer = window.setInterval(() => {{
            attempts += 1;
            if (focusFirst() || attempts >= 40) window.clearInterval(timer);
          }}, 75);
          focusFirst();
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def _first_field_label(scope: str) -> str | None:
    if scope.startswith("auth:"):
        return {
            "auth:phone": "Mobile number",
            "auth:otp": "One-time code",
            "auth:register": "Full name",
            "auth:pin": "Demo payment PIN",
        }.get(scope)
    if scope == "transfer":
        return "Phone number or VirtualPay ID"
    if scope == "history":
        return "Search transactions"
    if scope.startswith("accounts:"):
        _, view, _account_id, action = (scope.split(":", 3) + [""])[:4]
        if view in {"main_pin", "create_pin", "virtual_pin"}:
            return "Payment PIN"
        if view == "create_form":
            return "Name of virtual account"
        if view == "virtual":
            return {
                "add": "Amount",
                "withdraw": "Amount",
                "move": "Destination account",
                "manage": "Virtual account name",
            }.get(action)
    return None
