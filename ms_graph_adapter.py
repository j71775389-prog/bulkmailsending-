"""MS Graph adapter (basic stub)
This file provides a placeholder for Microsoft Graph mail sending.
Implement OAuth flow and full send logic when ready.
"""

import logging

logger = logging.getLogger('ms_graph_adapter')


def send_via_ms_graph(creds, to_addr, subject, html_body, plain_body=None):
    # Placeholder: real implementation requires OAuth token and HTTP POST to
    # https://graph.microsoft.com/v1.0/users/{id}/sendMail
    logger.info("MS Graph send stub called for %s", to_addr)
    # Return a simulated success for UI/demo
    return {"ok": True, "id": "ms_stub_12345"}
