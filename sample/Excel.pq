// Create a named Excel cell called ListingsPath containing the full path to listings.csv.
let
    Path = Excel.CurrentWorkbook(){[Name="ListingsPath"]}[Content]{0}[Column1],
    Source = Csv.Document(File.Contents(Path), [Delimiter=",", Encoding=65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"rating"}),
    Types = Table.TransformColumnTypes(Blanks, {{"rating", type number}, {"delivery", Int64.Type}}, "en-US"),
    Groups = Table.Group(Types, {"country"}, {
        {"Outlets", each Table.RowCount(_), Int64.Type},
        {"Rated", each List.NonNullCount([rating]), Int64.Type},
        {"Mean stars", each List.Average(List.RemoveNulls([rating])), type nullable number},
        {"Delivery share", each List.Average([delivery]), type number}
    })
in
    Table.Sort(Groups, {{"Delivery share", Order.Descending}})
