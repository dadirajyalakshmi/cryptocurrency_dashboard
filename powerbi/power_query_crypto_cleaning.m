// ============================================================================
// Cryptocurrency Market Intelligence - Power Query (M) cleaning script
// ============================================================================
// HOW TO USE (Power BI Desktop):
//   1. Home -> Get Data -> Text/CSV -> choose
//      data\raw\top_100_cryptocurrency_market_historical.csv -> Transform Data
//   2. In Power Query Editor: Home -> Advanced Editor
//   3. Select all existing code and replace it with the code of Query 1 below
//      (update the file path in the Source step if your folder is elsewhere).
//   4. Home -> Close & Preview -> rename the query to Clean_Crypto_Market.
//   5. Repeat Step 1 (Get Data) for each of Query 2, 3 and 4 using the same CSV,
//      then paste the matching code in Advanced Editor.
//
// Expected results:
//   Clean_Crypto_Market : 17,600 rows x 28 columns
//   Fact_Crypto_Market  : 17,600 rows x 19 columns
//   Dim_Cryptocurrency  : 143 rows
//   Dim_Date            : 178 rows (176 with data, 2 without)
// ============================================================================


// ----------------------------------------------------------------------------
// QUERY 1 - Clean_Crypto_Market  (flat analytical table)
// ----------------------------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\Users\dadir\OneDrive\Desktop\cryptocurrency_dashboard\data\raw\top_100_cryptocurrency_market_historical.csv"),
        [Delimiter = ",", Columns = 15, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // Step 1: correct data types (fetch_date -> Date, last_updated -> DateTimeZone)
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"fetch_date", type date}, {"rank", Int64.Type}, {"rank_category", type text},
        {"id", type text}, {"symbol", type text}, {"name", type text},
        {"current_price", type number}, {"market_cap", type number}, {"total_volume", type number},
        {"volume_market_cap_ratio", type number}, {"high_24h", type number}, {"low_24h", type number},
        {"price_range_24h", type number}, {"price_change_percentage_24h", type number},
        {"last_updated", type datetimezone}
    }),

    // Step 2: standardise text (trim + case)
    CleanedText = Table.TransformColumns(ChangedTypes, {
        {"id", each Text.Lower(Text.Trim(_)), type text},
        {"symbol", each Text.Upper(Text.Trim(_)), type text},
        {"name", each Text.Trim(_), type text},
        {"rank_category", each Text.Trim(_), type text}
    }),

    // Step 3: one canonical name/symbol per id (most recent observation wins)
    IdLookup = Table.Distinct(
        Table.Sort(
            Table.SelectColumns(CleanedText, {"id", "name", "symbol", "fetch_date"}),
            {{"fetch_date", Order.Descending}}
        ),
        {"id"}
    ),
    CanonicalNames = Table.RemoveColumns(IdLookup, {"fetch_date"}),
    MergedIdentity = Table.NestedJoin(CleanedText, {"id"}, CanonicalNames, {"id"}, "Identity", JoinKind.LeftOuter),
    ExpandedIdentity = Table.ExpandTableColumn(MergedIdentity, "Identity", {"name", "symbol"}, {"canonical_name", "canonical_symbol"}),
    RemovedOldIdentity = Table.RemoveColumns(ExpandedIdentity, {"name", "symbol"}),
    RenamedIdentity = Table.RenameColumns(RemovedOldIdentity, {{"canonical_name", "name"}, {"canonical_symbol", "symbol"}}),

    // Step 4: remove duplicate business keys (fetch_date + id) - raw data has 0 duplicates
    RemovedDuplicates = Table.Distinct(RenamedIdentity, {"fetch_date", "id"}),

    // Step 5: zero high/low = missing; validate the 24h range
    AddedHighLowValid = Table.AddColumn(RemovedDuplicates, "high_low_valid",
        each [high_24h] <> null and [low_24h] <> null and [high_24h] > 0 and [low_24h] > 0 and [high_24h] >= [low_24h],
        type logical),
    AddedCleanHigh = Table.AddColumn(AddedHighLowValid, "high_clean",
        each if [high_low_valid] then [high_24h] else null, type number),
    AddedCleanLow = Table.AddColumn(AddedCleanHigh, "low_clean",
        each if [high_low_valid] then [low_24h] else null, type number),
    RemovedRawRange = Table.RemoveColumns(AddedCleanLow, {"high_24h", "low_24h"}),
    RenamedRange = Table.RenameColumns(RemovedRawRange, {{"high_clean", "high_24h"}, {"low_clean", "low_24h"}}),

    // Step 6: recalculate price range, volatility %, and outlier flag
    AddedPriceRange = Table.AddColumn(RenamedRange, "price_range_24h",
        each if [high_24h] = null then null else [high_24h] - [low_24h], type number),
    AddedVolatility = Table.AddColumn(AddedPriceRange, "volatility_pct",
        each if [price_range_24h] = null then null else ([price_range_24h] / [low_24h]) * 100, type number),
    AddedOutsideFlag = Table.AddColumn(AddedVolatility, "price_outside_range",
        each [high_low_valid] and ([current_price] < [low_24h] or [current_price] > [high_24h]), type logical),

    // Step 7: keep meaningful zeros for volume; preserve NULL price change
    AddedVolume = Table.AddColumn(AddedOutsideFlag, "trading_volume",
        each if [total_volume] = null then 0 else [total_volume], type number),

    // Step 8: calendar attributes from fetch_date
    AddedYear = Table.AddColumn(AddedVolume, "year", each Date.Year([fetch_date]), Int64.Type),
    AddedQuarter = Table.AddColumn(AddedYear, "quarter", each "Q" & Text.From(Date.QuarterOfYear([fetch_date])), type text),
    AddedMonth = Table.AddColumn(AddedQuarter, "month", each Date.Month([fetch_date]), Int64.Type),
    AddedMonthName = Table.AddColumn(AddedMonth, "month_name", each Date.MonthName([fetch_date]), type text),
    AddedDay = Table.AddColumn(AddedMonthName, "day", each Date.Day([fetch_date]), Int64.Type),
    AddedWeekday = Table.AddColumn(AddedDay, "weekday", each Date.DayOfWeekName([fetch_date]), type text),
    AddedWeekdayNum = Table.AddColumn(AddedWeekday, "weekday_num", each Date.DayOfWeek([fetch_date], Day.Monday) + 1, Int64.Type),

    // Step 9: business categories
    AddedPriceChangeCategory = Table.AddColumn(AddedWeekdayNum, "price_change_category",
        each if [price_change_percentage_24h] = null then "No Data"
             else if [price_change_percentage_24h] > 0 then "Gainer"
             else if [price_change_percentage_24h] < 0 then "Loser"
             else "Unchanged", type text),
    AddedMarketCapCategory = Table.AddColumn(AddedPriceChangeCategory, "market_cap_category",
        each if [market_cap] >= 100000000000 then "Mega Cap"
             else if [market_cap] >= 10000000000 then "Large Cap"
             else if [market_cap] >= 1000000000 then "Mid Cap"
             else "Small Cap", type text),
    AddedVolatilityCategory = Table.AddColumn(AddedMarketCapCategory, "volatility_category",
        each if [volatility_pct] = null then "Insufficient Data"
             else if [volatility_pct] < 1 then "Low"
             else if [volatility_pct] < 3 then "Moderate"
             else if [volatility_pct] < 10 then "High"
             else "Very High", type text),

    // Step 10: UTC timestamp without timezone suffix
    AddedUpdatedUtc = Table.AddColumn(AddedVolatilityCategory, "updated_utc",
        each DateTimeZone.RemoveZone(DateTimeZone.ToUtc([last_updated])), type datetime),

    // Step 11: consistent column names and final column order
    RenamedColumns = Table.RenameColumns(AddedUpdatedUtc, {
        {"fetch_date", "date"}, {"id", "crypto_id"}, {"rank_category", "rank_category"},
        {"current_price", "current_price_usd"}, {"market_cap", "market_cap_usd"},
        {"trading_volume", "trading_volume_usd"}, {"high_24h", "high_24h_usd"},
        {"low_24h", "low_24h_usd"}, {"price_range_24h", "price_range_24h_usd"},
        {"price_change_percentage_24h", "price_change_pct_24h"}, {"volatility_pct", "volatility_pct_24h"},
        {"updated_utc", "last_updated_utc"}
    }),
    RemovedHelperColumns = Table.RemoveColumns(RenamedColumns, {"price_range_24h", "last_updated"}),
    FinalColumns = Table.SelectColumns(RemovedHelperColumns, {
        "date", "year", "quarter", "month", "month_name", "day", "weekday", "weekday_num",
        "crypto_id", "symbol", "name", "rank", "rank_category",
        "current_price_usd", "market_cap_usd", "trading_volume_usd", "volume_market_cap_ratio",
        "high_24h_usd", "low_24h_usd", "price_range_24h_usd", "price_change_pct_24h",
        "volatility_pct_24h", "price_change_category", "market_cap_category",
        "volatility_category", "high_low_valid", "price_outside_range", "last_updated_utc"
    }),
    SortedRows = Table.Sort(FinalColumns, {{"date", Order.Ascending}, {"rank", Order.Ascending}})
in
    SortedRows


// ----------------------------------------------------------------------------
// QUERY 2 - Fact_Crypto_Market  (created by referencing Clean_Crypto_Market)
// ----------------------------------------------------------------------------
// let
//     Source = Clean_Crypto_Market,
//     FactColumns = Table.SelectColumns(Source, {
//         "date", "crypto_id", "current_price_usd", "market_cap_usd", "trading_volume_usd",
//         "high_24h_usd", "low_24h_usd", "price_range_24h_usd", "price_change_pct_24h",
//         "volume_market_cap_ratio", "volatility_pct_24h", "rank", "rank_category",
//         "price_change_category", "market_cap_category", "volatility_category",
//         "high_low_valid", "price_outside_range", "last_updated_utc"
//     })
// in
//     FactColumns


// ----------------------------------------------------------------------------
// QUERY 3 - Dim_Cryptocurrency  (created by referencing Clean_Crypto_Market)
// ----------------------------------------------------------------------------
// let
//     Source = Clean_Crypto_Market,
//     Grouped = Table.Group(Source, {"crypto_id"}, {
//         {"symbol", each List.First([symbol]), type text},
//         {"name", each List.First([name]), type text},
//         {"first_seen_date", each List.Min([date]), type date},
//         {"last_seen_date", each List.Max([date]), type date},
//         {"days_present", each List.Count(List.Distinct([date])), Int64.Type},
//         {"last_seen_rank", each Table.Sort(_, {{"date", Order.Descending}}){0}[rank], Int64.Type},
//         {"rank_category", each Table.Sort(_, {{"date", Order.Descending}}){0}[rank_category], type text}
//     }),
//     Sorted = Table.Sort(Grouped, {{"last_seen_rank", Order.Ascending}})
// in
//     Sorted


// ----------------------------------------------------------------------------
// QUERY 4 - Dim_Date  (created from a blank query)
// ----------------------------------------------------------------------------
// let
//     StartDate = #date(2026, 4, 21),
//     EndDate = #date(2026, 10, 15),
//     AllDates = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
//     DateTable = Table.FromList(AllDates, Splitter.SplitByNothing(), {"date"}, null, ExtraValues.Error),
//     TypedDate = Table.TransformColumnTypes(DateTable, {{"date", type date}}),
//     AddedYear = Table.AddColumn(TypedDate, "year", each Date.Year([date]), Int64.Type),
//     AddedQuarter = Table.AddColumn(AddedYear, "quarter", each "Q" & Text.From(Date.QuarterOfYear([date])), type text),
//     AddedMonth = Table.AddColumn(AddedQuarter, "month", each Date.Month([date]), Int64.Type),
//     AddedMonthName = Table.AddColumn(AddedMonth, "month_name", each Date.MonthName([date]), type text),
//     AddedDay = Table.AddColumn(AddedMonthName, "day", each Date.Day([date]), Int64.Type),
//     AddedWeekday = Table.AddColumn(AddedDay, "weekday", each Date.DayOfWeekName([date]), type text),
//     AddedWeekdayNum = Table.AddColumn(AddedWeekday, "weekday_num", each Date.DayOfWeek([date], Day.Monday) + 1, Int64.Type),
//     AddedWeekend = Table.AddColumn(AddedWeekdayNum, "is_weekend", each [weekday_num] >= 6, type logical),
//     AddedHasData = Table.AddColumn(AddedWeekend, "has_data",
//         each List.Contains(Fact_Crypto_Market[date], [date]), type logical)
// in
//     AddedHasData
