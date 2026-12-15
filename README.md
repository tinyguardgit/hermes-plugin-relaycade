# Relaycade for Hermes

Browse player-ranked GameForge games and prepare your own listing. Ask Hermes to “show me this week’s Relaycade chart” or “prepare a Relaycade listing for my GameForge game.”

The chart tool reads the public JSON chart at https://relaycade.peck-del.chatgpt.site/api/chart when requested. If the operator is still previewing the arcade privately, the public chart will be unavailable. The submission tool creates a prefilled browser link. The creator reviews it and chooses whether to publish their listing.

The plugin has no dependencies, background tasks, telemetry, filesystem reads or credential requirements. Preparing a submission sends nothing over the network. Opening the resulting link sends the prefilled details to the arcade.

For local installation, place this folder at `~/.hermes/plugins/relaycade`, run `hermes plugins enable relaycade`, and start a fresh Hermes session. Validate the folder with `hermes plugins validate ./plugin/relaycade` from the Relaycade project root. Game creation and export use the separate [GameForge plugin](https://hermesagent.com/marketplace/gameforge).

