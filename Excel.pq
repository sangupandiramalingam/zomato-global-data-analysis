// Optional independent check. Name one Excel cell OutletsPath and enter the path to data/outlets.csv.
let
    Path = Excel.CurrentWorkbook(){[Name="OutletsPath"]}[Content]{0}[Column1],
    Source = Csv.Document(File.Contents(Path), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Trimmed = Table.TransformColumns(Headers, {{"Country", Text.Trim}, {"City", Text.Trim}, {"Cuisine", Text.Trim}}),
    Blanks = Table.ReplaceValue(Trimmed, "", null, Replacer.ReplaceValue, {"Rating", "Cost"}),
    Typed = Table.TransformColumnTypes(Blanks, {{"Outlet", Int64.Type}, {"Rating", type number}, {"Cost", Int64.Type},
           {"Tier", Int64.Type}, {"Votes", Int64.Type}, {"Delivery", Int64.Type}}, "en-US"),
    Unique = Table.Distinct(Typed),
    Checked = if Table.RowCount(Unique) <> List.Count(List.Distinct(Unique[Outlet]))
              then error "Conflicting outlet IDs" else Unique,
    Segments = Table.Group(Checked, {"Country","City","Tier"}, {
        {"Outlets", each Table.RowCount(_), Int64.Type},
        {"Rated", each List.NonNullCount([Rating]), Int64.Type},
        {"Star sum", each List.Sum([Rating] & {0}), type number},
        {"Delivery", each List.Sum([Delivery]), Int64.Type},
        {"Priced", each List.NonNullCount([Cost]), Int64.Type},
        {"Cost sum (local)", each List.Sum([Cost] & {0}), type number},
        {"Votes", each List.Sum([Votes]), Int64.Type}
    })
in
    Table.Sort(Segments, {{"Country",Order.Ascending},{"City",Order.Ascending},{"Tier",Order.Ascending}})
