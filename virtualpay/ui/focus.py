import streamlit as st


def focus_first_field(scope: str) -> None:
    """Focus the first main-page control once when the active view changes."""
    if st.session_state.get("_autofocus_scope") == scope:
        return
    st.session_state._autofocus_scope = scope
    st.html(
        """
        <script>
        (() => {
          let attempts = 0;
          const focusFirst = () => {
            const field = document.querySelector(
              '[data-testid="stMain"] input:not([type="hidden"]):not([disabled]),' +
              '[data-testid="stMain"] textarea:not([disabled]),' +
              '[data-testid="stMain"] [role="combobox"],' +
              '[data-testid="stMain"] [role="radio"]'
            );
            if (field) {
              field.focus({ preventScroll: true });
              return true;
            }
            return false;
          };
          const timer = window.setInterval(() => {
            attempts += 1;
            if (focusFirst() || attempts >= 20) window.clearInterval(timer);
          }, 100);
          focusFirst();
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )
