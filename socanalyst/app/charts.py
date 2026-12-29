import altair as alt

from socanalyst.app.views import NORMAL, SUSPICIOUS

NAVY = "#1D4480"
ORANGE = "#E8590C"
FINDING_COLOR = alt.Color(
    "Finding:N", scale=alt.Scale(domain=[NORMAL, SUSPICIOUS], range=[NAVY, ORANGE]),
    legend=alt.Legend(orient="top", title=None),
)
COUNT_AXIS = alt.Axis(tickMinStep=1, format="d")


def timeline_chart(rows: list[dict]) -> alt.Chart:
    return (
        alt.Chart(alt.Data(values=rows), height=240)
        .mark_bar(size=14)
        .encode(
            x=alt.X("Start:T", title=None, axis=alt.Axis(format="%d %b %H:%M", labelOverlap=True)),
            y=alt.Y("Lines:Q", title="Log lines", axis=COUNT_AXIS),
            color=FINDING_COLOR,
            tooltip=[alt.Tooltip("Start:T", format="%d %b %H:%M"), "Finding:N", "Lines:Q"],
        )
    )


def source_chart(rows: list[dict]) -> alt.Chart:
    return (
        alt.Chart(alt.Data(values=rows), height=260)
        .mark_bar()
        .encode(
            x=alt.X("Lines:Q", title="Log lines", axis=COUNT_AXIS),
            y=alt.Y("Source IP:N", sort="-x", title=None),
            color=FINDING_COLOR,
            tooltip=["Source IP:N", "Finding:N", "Lines:Q"],
        )
    )


def stage_chart(counts: dict[str, int]) -> alt.Chart:
    rows = [{"Stage": stage, "Alerts": count} for stage, count in counts.items()]
    return (
        alt.Chart(alt.Data(values=rows), height=260)
        .mark_bar(color=ORANGE)
        .encode(
            x=alt.X("Alerts:Q", axis=COUNT_AXIS),
            y=alt.Y("Stage:N", sort=list(counts), title=None, axis=alt.Axis(labelLimit=200)),
            tooltip=["Stage:N", "Alerts:Q"],
        )
    )
