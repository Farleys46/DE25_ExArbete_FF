
-- Add a schema "gold"
CREATE SCHEMA IF NOT EXISTS gold;
SET search_path TO gold;

-- Exported from DBDiagram.io after building star schema there. 
CREATE TABLE IF NOT EXISTS "dim_date" (
  "date_key" date PRIMARY KEY,
  "year" smallint NOT NULL,
  "quarter" smallint NOT NULL,
  "quarter_label" varchar NOT NULL,
  "year_quarter" varchar NOT NULL,
  "month" smallint NOT NULL,
  "month_name" varchar NOT NULL,
  "year_month" varchar UNIQUE NOT NULL,
  "is_complete_year" boolean NOT NULL
);

CREATE TABLE IF NOT EXISTS "dim_auction_house" (
  "auction_house_key" int PRIMARY KEY,
  "auction_slug" varchar UNIQUE NOT NULL,
  "auction_name" varchar NOT NULL,
  "url" varchar,
  "buyers_fee_pct" float NOT NULL,
  "sellers_fee_pct" float NOT NULL,
  "reserve_fee" float NOT NULL,
  "listing_fee" float NOT NULL,
  "base_currency" varchar
);

CREATE TABLE IF NOT EXISTS "dim_distillery" (
  "distillery_key" int PRIMARY KEY,
  "distillery_slug" varchar UNIQUE NOT NULL,
  "distillery_name" varchar NOT NULL,
  "country" varchar NOT NULL,
  "active_months_count" int NOT NULL
);

CREATE TABLE IF NOT EXISTS "fact_auction_monthly" (
  "date_key" date NOT NULL REFERENCES "dim_date" ("date_key") DEFERRABLE INITIALLY IMMEDIATE,
  "auction_house_key" int NOT NULL REFERENCES "dim_auction_house" ("auction_house_key") DEFERRABLE INITIALLY IMMEDIATE,
  "winning_bid_mean_gbp" float NOT NULL,
  "winning_bid_mean_sek" float NOT NULL,
  "trading_volume_gbp" float NOT NULL,
  "trading_volume_sek" float NOT NULL,
  "lots_count" int NOT NULL,
  PRIMARY KEY ("date_key", "auction_house_key")
);

CREATE TABLE IF NOT EXISTS "fact_distillery_monthly" (
  "date_key" date NOT NULL REFERENCES "dim_date" ("date_key") DEFERRABLE INITIALLY IMMEDIATE,
  "distillery_key" int NOT NULL REFERENCES "dim_distillery" ("distillery_key") DEFERRABLE INITIALLY IMMEDIATE,
  "winning_bid_min_gbp" float,
  "winning_bid_mean_gbp" float NOT NULL,
  "winning_bid_max_gbp" float NOT NULL,
  "trading_volume_gbp" float NOT NULL,
  "winning_bid_min_sek" float,
  "winning_bid_mean_sek" float NOT NULL,
  "winning_bid_max_sek" float NOT NULL,
  "trading_volume_sek" float NOT NULL,
  "lots_count" int NOT NULL,
  PRIMARY KEY ("date_key", "distillery_key")
);

CREATE TABLE IF NOT EXISTS "fact_market_monthly" (
  "date_key" date PRIMARY KEY REFERENCES "dim_date" ("date_key") DEFERRABLE INITIALLY IMMEDIATE,
  "gbp_sek_avg" float NOT NULL,
  "usd_sek_avg" float NOT NULL,
  "omxs30_sek" float NOT NULL,
  "sp500_usd" float NOT NULL,
  "sp500_sek" float NOT NULL,
  "whisky_weighted_mean_gbp" float NOT NULL,
  "whisky_weighted_mean_sek" float NOT NULL,
  "whisky_total_volume_sek" float NOT NULL,
  "whisky_total_lots_count" int NOT NULL,
  "omxs30_index_100" float NOT NULL,
  "sp500_sek_index_100" float NOT NULL,
  "whisky_sek_index_100" float NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_auction_house ON "fact_auction_monthly" ("auction_house_key");
CREATE INDEX IF NOT EXISTS idx_fact_distillery ON "fact_distillery_monthly" ("distillery_key");

COMMENT ON TABLE "dim_date" IS 'Gemensam tidsdimension för samtliga tabeller månadsvis';

COMMENT ON COLUMN "dim_date"."date_key" IS 'Alltid den 1:a i månaden (YYYY-MM-01), 2009-01-01 till 2024-11-01';

COMMENT ON COLUMN "dim_date"."quarter" IS '1-4';

COMMENT ON COLUMN "dim_date"."quarter_label" IS 'Q1-Q4';

COMMENT ON COLUMN "dim_date"."year_quarter" IS 't.ex. 2024-Q1';

COMMENT ON COLUMN "dim_date"."month" IS '1-12';

COMMENT ON COLUMN "dim_date"."month_name" IS 'Månadsnamn för visning i grafer';

COMMENT ON COLUMN "dim_date"."year_month" IS 'YYYY-MM, t.ex. 2024-11';

COMMENT ON COLUMN "dim_date"."is_complete_year" IS 'True för 2009-2023 (12 mån), False för 2024 (11 mån)';

COMMENT ON TABLE "dim_auction_house" IS 'Metadata och avgiftsstruktur för de 31 auktionshusen.';

COMMENT ON COLUMN "dim_auction_house"."auction_house_key" IS 'Surrogatnyckel';

COMMENT ON COLUMN "dim_auction_house"."auction_slug" IS 'Naturlig affärsnyckel från Whisky Hunter';

COMMENT ON COLUMN "dim_auction_house"."buyers_fee_pct" IS 'Köparprovision i procent';

COMMENT ON COLUMN "dim_auction_house"."sellers_fee_pct" IS 'Säljarprovision i procent';

COMMENT ON COLUMN "dim_auction_house"."reserve_fee" IS 'Reservationsavgift i base_currency';

COMMENT ON COLUMN "dim_auction_house"."listing_fee" IS 'Uppläggningsavgift i base_currency';

COMMENT ON TABLE "dim_distillery" IS 'Metadata för de 314 destillerierna.';

COMMENT ON COLUMN "dim_distillery"."distillery_key" IS 'Surrogatnyckel';

COMMENT ON COLUMN "dim_distillery"."distillery_slug" IS 'Naturlig affärsnyckel från Whisky Hunter';

COMMENT ON COLUMN "dim_distillery"."distillery_name" IS 'Officiellt namn från distilleries_info (undviker namnvarianter)';

COMMENT ON COLUMN "dim_distillery"."country" IS 'Scotland och United Kingdom hålls separat enligt branschstandard';

COMMENT ON COLUMN "dim_distillery"."active_months_count" IS 'Antal månader (av 191) med auktionsdata – används för att filtrera bort tunn historik i Power BI';

COMMENT ON TABLE "fact_auction_monthly" IS 'Granularitet: 1 rad per auktionshus och månad. all_auctions_lots_count och auction_name är bortrensade.';

COMMENT ON COLUMN "fact_auction_monthly"."winning_bid_mean_sek" IS 'Omräknat med månadssnitt GBP/SEK';

COMMENT ON TABLE "fact_distillery_monthly" IS 'Granularitet: 1 rad per destilleri och månad.';

COMMENT ON COLUMN "fact_distillery_monthly"."winning_bid_min_gbp" IS 'Nullable: 0 GBP i rådata tvättas till NULL';

COMMENT ON COLUMN "fact_distillery_monthly"."winning_bid_min_sek" IS 'Nullable: följer winning_bid_min_gbp';

COMMENT ON TABLE "fact_market_monthly" IS 'Granularitet: 1 rad per månad (191 rader). Samlar börsindex, valutakurser och totalmarknadens whiskybenchmark.';

COMMENT ON COLUMN "fact_market_monthly"."gbp_sek_avg" IS 'Månadssnitt av Riksbankens bankdagskurser (SEKGBPPMI)';

COMMENT ON COLUMN "fact_market_monthly"."usd_sek_avg" IS 'Månadssnitt av Riksbankens bankdagskurser (SEKUSDPMI)';

COMMENT ON COLUMN "fact_market_monthly"."sp500_sek" IS 'sp500_usd * usd_sek_avg';

COMMENT ON COLUMN "fact_market_monthly"."whisky_weighted_mean_gbp" IS 'Marknadens viktade snittpris: SUM(trading_volume_gbp) / SUM(lots_count)';

COMMENT ON COLUMN "fact_market_monthly"."whisky_weighted_mean_sek" IS 'Marknadens viktade snittpris i SEK';

COMMENT ON COLUMN "fact_market_monthly"."whisky_total_volume_sek" IS 'Total omsättning över samtliga auktionshus i SEK månadsvis';

COMMENT ON COLUMN "fact_market_monthly"."whisky_total_lots_count" IS 'Totalt antal sålda lots över samtliga auktionshus';

COMMENT ON COLUMN "fact_market_monthly"."omxs30_index_100" IS 'Bas 100 = 2009-01-01 (SEK)';

COMMENT ON COLUMN "fact_market_monthly"."sp500_sek_index_100" IS 'Bas 100 = 2009-01-01 (SEK)';

COMMENT ON COLUMN "fact_market_monthly"."whisky_sek_index_100" IS 'Bas 100 = 2009-01-01 (viktat snitt i SEK)';

ALTER TABLE "fact_auction_monthly" ADD FOREIGN KEY ("date_key") REFERENCES "dim_date" ("date_key") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "fact_auction_monthly" ADD FOREIGN KEY ("auction_house_key") REFERENCES "dim_auction_house" ("auction_house_key") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "fact_distillery_monthly" ADD FOREIGN KEY ("date_key") REFERENCES "dim_date" ("date_key") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "fact_distillery_monthly" ADD FOREIGN KEY ("distillery_key") REFERENCES "dim_distillery" ("distillery_key") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "fact_market_monthly" ADD FOREIGN KEY ("date_key") REFERENCES "dim_date" ("date_key");