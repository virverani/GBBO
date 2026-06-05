#!/usr/bin/env python3
"""Creates a Power BI Project (.pbip) for the GBBO Dataset."""

import json
import uuid
from pathlib import Path

DATA_DIR = Path(r"C:\Users\virve\Downloads\GBBO_Dataset")
OUTPUT_DIR = Path(r"C:\Users\virve\Downloads\GBBO_Report")


def uid():
    return str(uuid.uuid4())


def fp(filename):
    """Escape Windows path for use inside an M string literal."""
    return str(DATA_DIR / filename).replace("\\", "\\\\")


# ── M Expressions ─────────────────────────────────────────────────────────────

def csv_source(fname):
    return f'    Source = Csv.Document(File.Contents("{fp(fname)}"),[Delimiter=",", Encoding=65001]),'


BAKERS_M = "\n".join([
    "let",
    csv_source("Bakers.csv"),
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",'
    '{{"Season", Int64.Type}, {"Baker", type text}, {"Age", Int64.Type},'
    ' {"Gender", type text}, {"Image Link", type text}})',
    "in",
    '    #"Changed Type"',
])

SEASONS_M = "\n".join([
    "let",
    csv_source("Seasons.csv"),
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",'
    '{{"Season", Int64.Type}, {"Hosts", type text}, {"Judges", type text},'
    ' {"Network", type text}, {"Winner", type text}, {"Year", Int64.Type},'
    ' {"PBS Season", type text}, {"Netflix Collection", type text},'
    ' {"Roku Season", type text}, {"Location", type text}}),',
    '    #"Grouped Rows" = Table.Group(#"Changed Type",'
    ' {"Season", "Network", "Winner", "Year", "PBS Season", "Netflix Collection", "Roku Season", "Location"},'
    ' {{"Hosts", each Text.Combine(List.Distinct([Hosts]), ", "), type text},'
    '  {"Judges", each Text.Combine(List.Distinct([Judges]), ", "), type text}})',
    "in",
    '    #"Grouped Rows"',
])

EPISODES_M = "\n".join([
    "let",
    csv_source("Episodes.csv"),
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",'
    '{{"Airdate", type date}, {"Season", Int64.Type}, {"Episode", Int64.Type},'
    ' {"Theme", type text}, {"Signature", type text}, {"Signature Time (min)", Int64.Type},'
    ' {"Technical", type text}, {"Technical Time (min)", Int64.Type},'
    ' {"Showstopper", type text}, {"Showstopper Time (min)", Int64.Type},'
    ' {"MyRating (out of 10)", type number}, {"MyViewership", type number}}),',
    '    #"Added SeasonEpisode" = Table.AddColumn(#"Changed Type", "SeasonEpisode",'
    ' each "s" & Text.From([Season]) & "e" & Text.From([Episode]), type text)',
    "in",
    '    #"Added SeasonEpisode"',
])

OUTCOMES_M = "\n".join([
    "let",
    csv_source("Outcomes.csv"),
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",'
    '{{"SeasonEpisode", type text}, {"Baker", type text},'
    ' {"Star Baker", Int64.Type}, {"Did well", Int64.Type}, {"Safe", Int64.Type},'
    ' {"At risk", Int64.Type}, {"Eliminated", Int64.Type},'
    ' {"Absent", Int64.Type}, {"Handshake", Int64.Type}})',
    "in",
    '    #"Changed Type"',
])

CHALLENGEBAKES_M = "\n".join([
    "let",
    csv_source("ChallengeBakes.csv"),
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",'
    '{{"Season", Int64.Type}, {"Episode", Int64.Type}, {"Baker", type text},'
    ' {"SeasonEpisode", type text}, {"Signature Bake", type text},'
    ' {"Rank in Technical", Int64.Type}, {"Showstopper", type text}, {"Status", type text}})',
    "in",
    '    #"Changed Type"',
])


# ── model.bim helpers ─────────────────────────────────────────────────────────

def make_col(name, data_type):
    return {
        "name": name,
        "dataType": data_type,
        "lineageTag": uid(),
        "sourceColumn": name,
        "annotations": [{"name": "SummarizationSetBy", "value": "Automatic"}],
    }


def make_table(name, m_expr, columns):
    return {
        "name": name,
        "lineageTag": uid(),
        "columns": columns,
        "partitions": [{
            "name": "Partition",
            "mode": "import",
            "source": {"type": "m", "expression": m_expr},
        }],
    }


def make_rel(from_tbl, from_col, to_tbl, to_col):
    return {
        "name": uid(),
        "fromTable": from_tbl,
        "fromColumn": from_col,
        "toTable": to_tbl,
        "toColumn": to_col,
    }


# ── Tables ────────────────────────────────────────────────────────────────────

TABLES = [
    make_table("Bakers", BAKERS_M, [
        make_col("Season", "int64"),
        make_col("Baker", "string"),
        make_col("Age", "int64"),
        make_col("Gender", "string"),
        make_col("Image Link", "string"),
    ]),
    make_table("Seasons", SEASONS_M, [
        make_col("Season", "int64"),
        make_col("Network", "string"),
        make_col("Winner", "string"),
        make_col("Year", "int64"),
        make_col("PBS Season", "string"),
        make_col("Netflix Collection", "string"),
        make_col("Roku Season", "string"),
        make_col("Location", "string"),
        make_col("Hosts", "string"),
        make_col("Judges", "string"),
    ]),
    make_table("Episodes", EPISODES_M, [
        make_col("Airdate", "dateTime"),
        make_col("Season", "int64"),
        make_col("Episode", "int64"),
        make_col("Theme", "string"),
        make_col("Signature", "string"),
        make_col("Signature Time (min)", "int64"),
        make_col("Technical", "string"),
        make_col("Technical Time (min)", "int64"),
        make_col("Showstopper", "string"),
        make_col("Showstopper Time (min)", "int64"),
        make_col("MyRating (out of 10)", "double"),
        make_col("MyViewership", "double"),
        make_col("SeasonEpisode", "string"),
    ]),
    make_table("Outcomes", OUTCOMES_M, [
        make_col("SeasonEpisode", "string"),
        make_col("Baker", "string"),
        make_col("Star Baker", "int64"),
        make_col("Did well", "int64"),
        make_col("Safe", "int64"),
        make_col("At risk", "int64"),
        make_col("Eliminated", "int64"),
        make_col("Absent", "int64"),
        make_col("Handshake", "int64"),
    ]),
    make_table("ChallengeBakes", CHALLENGEBAKES_M, [
        make_col("Season", "int64"),
        make_col("Episode", "int64"),
        make_col("Baker", "string"),
        make_col("SeasonEpisode", "string"),
        make_col("Signature Bake", "string"),
        make_col("Rank in Technical", "int64"),
        make_col("Showstopper", "string"),
        make_col("Status", "string"),
    ]),
]

RELATIONSHIPS = [
    make_rel("Bakers", "Season", "Seasons", "Season"),
    make_rel("Episodes", "Season", "Seasons", "Season"),
    make_rel("ChallengeBakes", "SeasonEpisode", "Episodes", "SeasonEpisode"),
    make_rel("Outcomes", "SeasonEpisode", "Episodes", "SeasonEpisode"),
]

MODEL_BIM = {
    "name": "SemanticModel",
    "compatibilityLevel": 1550,
    "model": {
        "culture": "en-US",
        "dataAccessOptions": {
            "legacyRedirects": True,
            "returnErrorValuesAsNull": True,
        },
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "tables": TABLES,
        "relationships": RELATIONSHIPS,
        "annotations": [
            {
                "name": "PBI_QueryOrder",
                "value": '["Bakers","Seasons","Episodes","Outcomes","ChallengeBakes"]',
            },
            {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
            {"name": "PBIDesktopVersion", "value": "2.137.751.0 (24.07)"},
        ],
    },
}


# ── Report ────────────────────────────────────────────────────────────────────

THEME_CFG = json.dumps({
    "version": "0",
    "themeCollection": {
        "baseTheme": {"name": "CY24SU06", "version": "5.53", "type": 2}
    },
})


def make_table_visual(entity, columns, x=20, y=20, width=1240, height=680):
    alias = entity[0].lower()
    visual_id = uid()

    query = {
        "Version": 2,
        "From": [{"Name": alias, "Entity": entity, "Type": 0}],
        "Select": [
            {
                "Column": {
                    "Expression": {"SourceRef": {"Source": alias}},
                    "Property": c,
                },
                "Name": f"{entity}.{c}",
            }
            for c in columns
        ],
    }

    data_transforms = {
        "objects": {},
        "selects": [
            {"displayName": c, "queryName": f"{entity}.{c}", "roles": {"Values": True}}
            for c in columns
        ],
    }

    config = {
        "name": visual_id,
        "layouts": [{
            "id": 0,
            "position": {
                "x": float(x), "y": float(y), "z": 1000.0,
                "height": float(height), "width": float(width), "tabOrder": 0,
            },
        }],
        "singleVisual": {
            "visualType": "tableEx",
            "projectionMapping": {
                "Values": [
                    {"queryRef": f"{entity}.{c}", "active": False} for c in columns
                ]
            },
            "objects": {
                "general": [{"properties": {
                    "outspacePane": {"expr": {"Literal": {"Value": "0D"}}},
                    "expanded": {"expr": {"Literal": {"Value": "1D"}}},
                }}]
            },
            "vcObjects": {},
            "drillFilterOtherVisuals": True,
            "hasDefaultSort": True,
        },
    }

    return {
        "id": visual_id,
        "x": float(x), "y": float(y), "z": 1000.0,
        "width": float(width), "height": float(height),
        "config": json.dumps(config),
        "filters": "[]",
        "query": json.dumps(query),
        "dataTransforms": json.dumps(data_transforms),
    }


def make_page(name, display_name, ordinal, containers):
    return {
        "id": uid(),
        "name": name,
        "displayName": display_name,
        "config": THEME_CFG,
        "displayOption": 1,
        "height": 720.0,
        "width": 1280.0,
        "visualContainers": containers,
        "ordinal": ordinal,
    }


REPORT_JSON = {
    "id": uid(),
    "resourcePackages": [{
        "resourcePackage": {
            "disabled": False,
            "items": [{"type": 202, "path": "BaseThemes/CY24SU06.json", "name": "CY24SU06"}],
            "name": "SharedResources",
            "type": 2,
        }
    }],
    "sections": [
        make_page("Section1", "Bakers", 0, [
            make_table_visual("Bakers", ["Baker", "Season", "Age", "Gender"]),
        ]),
        make_page("Section2", "Seasons", 1, [
            make_table_visual(
                "Seasons",
                ["Season", "Year", "Network", "Winner", "Hosts", "Judges", "Location"],
            ),
        ]),
        make_page("Section3", "Episodes", 2, [
            make_table_visual(
                "Episodes",
                ["Season", "Episode", "Theme", "Airdate", "MyRating (out of 10)", "MyViewership"],
            ),
        ]),
        make_page("Section4", "Outcomes", 3, [
            make_table_visual(
                "Outcomes",
                ["SeasonEpisode", "Baker", "Star Baker", "Did well", "Safe", "At risk", "Eliminated", "Handshake"],
            ),
        ]),
        make_page("Section5", "Challenge Bakes", 4, [
            make_table_visual(
                "ChallengeBakes",
                ["Season", "Episode", "Baker", "Signature Bake", "Rank in Technical", "Status"],
            ),
        ]),
    ],
    "config": THEME_CFG,
    "filters": "[]",
    "version": "5.53",
}


# ── Write files ───────────────────────────────────────────────────────────────

def wj(path, data):
    Path(path).write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


dataset_dir = OUTPUT_DIR / "GBBO.Dataset"
report_dir = OUTPUT_DIR / "GBBO.Report"
dataset_dir.mkdir(parents=True, exist_ok=True)
report_dir.mkdir(parents=True, exist_ok=True)

wj(OUTPUT_DIR / "GBBO.pbip", {
    "version": "1.0",
    "artifacts": [{"report": {"path": "GBBO.Report"}}],
    "settings": {"enableTmdlFormat": False},
})

wj(dataset_dir / ".platform", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
    "metadata": {"type": "SemanticModel", "displayName": "GBBO"},
    "config": {"version": "2.0", "logicalId": uid()},
})

wj(dataset_dir / "definition.pbidataset", {"version": "1.0", "mode": "import"})

wj(dataset_dir / "model.bim", MODEL_BIM)

wj(report_dir / ".platform", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
    "metadata": {"type": "Report", "displayName": "GBBO Report"},
    "config": {"version": "2.0", "logicalId": uid()},
})

wj(report_dir / "definition.pbir", {
    "version": "1.0",
    "datasetReference": {"byPath": {"path": "../GBBO.Dataset"}},
})

wj(report_dir / "report.json", REPORT_JSON)

print(f"Power BI project created at: {OUTPUT_DIR}")
print(f"Open in Power BI Desktop: {OUTPUT_DIR / 'GBBO.pbip'}")
