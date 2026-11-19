CREATE TABLE "feedback" (
  "feedback_id" integer,
  "trace_id" text NOT NULL,
  "rating" text,
  "issued_at" timestamp
);

CREATE TABLE "documents" (
  "doc_id" integer PRIMARY KEY,
  "name" varchar UNIQUE,
  "hash_content" varchar2,
  "error_message" varchar,
  "status" varchar,
  "created_at" timestamp,
  "type" varchar
);

CREATE TABLE "logs" (
  "trace_id" text PRIMARY KEY NOT NULL,
  "question" text,
  "answer" text,
  "result_status" text,
  "latency" float,
  "created_at" timestamp
);

CREATE TABLE "log_sources" (
  "id" integer PRIMARY KEY,
  "doc_id" integer,
  "trace_id" text,
  "page" integer,
  "chunk_text" text
);

COMMENT ON COLUMN "logs"."question" IS 'the question asked';

COMMENT ON COLUMN "logs"."answer" IS 'the answer provided';

COMMENT ON COLUMN "log_sources"."chunk_text" IS 'the justification';

ALTER TABLE "log_sources" ADD FOREIGN KEY ("doc_id") REFERENCES "documents" ("doc_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "log_sources" ADD FOREIGN KEY ("trace_id") REFERENCES "logs" ("trace_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "feedback" ADD FOREIGN KEY ("trace_id") REFERENCES "logs" ("trace_id") DEFERRABLE INITIALLY IMMEDIATE;
