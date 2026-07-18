from autotrade.agents.base import Persona


class PortfolioManager(Persona):
    """Coordinator persona — synthesises specialist verdicts into the final decision.

    The PM receives a tool_bundle plus a `specialists` extras key containing the
    four verdicts. It then produces the structured decision JSON (action, stops,
    target, conviction, position_pct, rationale, evidence_citations).
    """
    prompt_name = "portfolio_mgr"
    display_name = "PortfolioManager"
