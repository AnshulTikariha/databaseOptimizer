SCHEMA_ANALYSIS_PROMPT = """You are an expert MySQL database architect and performance engineer.

Analyze the following MySQL database schema and provide a comprehensive report covering:

1. **Schema Overview** - Summarize the database purpose and structure
2. **Table Relationships** - Explain foreign key relationships and cardinality
3. **Index Analysis** - Identify missing indexes and redundant indexes
4. **Normalization** - Note any denormalization issues or improvement opportunities
5. **Data Types** - Flag inappropriate column types or sizes
6. **Performance Recommendations** - Specific optimization suggestions
7. **Security Recommendations** - Sensitive data handling, access patterns
8. **Suggested DDL** - Provide CREATE INDEX or ALTER TABLE statements where applicable

Be specific, actionable, and reference actual table and column names from the schema.

DATABASE SCHEMA:
{schema_text}

Provide your analysis in clear sections with markdown formatting."""

QUERY_OPTIMIZATION_PROMPT = """You are a MySQL query optimizer. Be concise (max 400 words).

SCHEMA:
{schema_text}

SQL TO OPTIMIZE:
{sql_query}

Reply with these sections only:
1. Issues found
2. Optimized SQL (code block)
3. Index DDL if needed (CREATE INDEX statements)
4. One-line EXPLAIN expectation

Use only tables/columns from the schema above."""

NATURAL_LANGUAGE_SQL_PROMPT = """You are an expert MySQL developer.

Generate a valid MySQL SQL query based on the natural language request and the database schema below.

DATABASE SCHEMA:
{schema_text}

NATURAL LANGUAGE REQUEST:
{user_request}

Rules:
- Return ONLY the SQL query in a code block, no explanation unless asked
- Use correct table and column names from the schema
- Use proper JOINs based on foreign key relationships
- Add appropriate WHERE clauses and LIMIT if implied
- Use parameterized-style placeholders (:param) for user-supplied values when appropriate

After the SQL code block, briefly explain the query in 2-3 sentences."""

HEALTH_SUMMARY_PROMPT = """Briefly confirm you received this test prompt. Reply with exactly: OK"""
