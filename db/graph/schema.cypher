CREATE CONSTRAINT account_id IF NOT EXISTS
FOR (account:Account)
REQUIRE account.id IS UNIQUE;

CREATE CONSTRAINT post_id IF NOT EXISTS
FOR (post:Post)
REQUIRE post.id IS UNIQUE;

CREATE CONSTRAINT topic_name IF NOT EXISTS
FOR (topic:Topic)
REQUIRE topic.name IS UNIQUE;

CREATE CONSTRAINT agent_id IF NOT EXISTS
FOR (agent:Agent)
REQUIRE agent.id IS UNIQUE;

// Relationship examples:
// (:Account)-[:FOLLOWS]->(:Account)
// (:Account)-[:AUTHORED]->(:Post)
// (:Post)-[:MENTIONS]->(:Topic)
// (:Agent)-[:GENERATED]->(:Post)
// (:Agent)-[:USED_MEMORY]->(:Memory)
// (:ModerationDecision)-[:APPLIES_TO]->(:Post)
