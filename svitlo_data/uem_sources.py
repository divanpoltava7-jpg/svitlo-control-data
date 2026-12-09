"""Candidate source metadata, not a claim of live schedule availability."""
REFERENCE = "https://github.com/fastiuk/ukraine-energy-monitor/blob/main/docs/SOURCES.md"
SOURCES = {
    "cek": ("https://app.yasno.ua/api/blackout-service/public/shutdowns/regions/3/dsos/303/planned-outages", "json"),
    "mykolaivoblenergo": ("https://off.energy.mk.ua/api/v2/schedule/active", "json"),
    "kirovohradoblenergo": ("https://t.me/s/SvitloKropyvnytskyiMisto", "text"),
    "chernivtsioblenergo": ("https://oblenergo.cv.ua/shutdowns/", "html"),
    "volynoblenergo": ("https://api-voe-poweron.inneti.net/api/options?option_key[]=pw_gpv_image_today&option_key[]=pw_gpv_image_tomorrow", "png"),
    "sumyoblenergo": ("https://www.soe.com.ua/press-service/news", "png"),
}

def expected_groups(operator):
    if operator not in SOURCES:
        raise ValueError("Unknown candidate operator")
    if operator == "chernivtsioblenergo":
        return [str(i) for i in range(1, 13)]
    return [f"{i}.{j}" for i in range(1, 7) for j in (1, 2)]

def include_pending_candidates(report):
    """Preserve real rows; list expected queues separately as unverified."""
    for op in report["operators"]:
        operator = op["operator"]
        if operator not in SOURCES or op["groups"]:
            continue
        op["expected_groups"] = [
            {"group": group, "days": {
                day: {"quality": "pending_source_validation", "source": SOURCES[operator][0]}
                for day in report["dates"]}}
            for group in expected_groups(operator)]
    return report
