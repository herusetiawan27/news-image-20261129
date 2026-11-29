[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/herusetiawan27/news-image-20261129/rank.svg)](https://make.fun/leaderboard)
[![reward](https://make.fun/badge/news-image-20261129/herusetiawan27/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# news-image-20261129

A single image summing up the world news of Sunday 29 November 2026,
drawn as a newspaper front page: "The World Today", Sunday 29 November 2026.
Entry for the make.fun competition `news-image-20261129` ($100);
deadline 1 December 2026, 08:00 WITA.

Run it with `node main.ts`: the front page, held in this repository as
`entry.png` (1024x1024), is written byte for byte to `/output/entry.png`.
No network is needed. Before copying, the program proves the image is
sound — PNG signature, the 1 MiB size cap, and a CRC-32 pass over every
chunk — so a damaged file fails the run instead of shipping.

## The six stories

Each one happened, or was first reported, on Sunday 29 November 2026:

- **SPAIN VOTES AS FAR RIGHT EYES FIRST TASTE OF POWER** — Spaniards voted in a snap election that could end Pedro Sánchez's eight years in office and bring the far right into national government for the first time since democracy returned; the People's Party leads at about 31%, with Vox, at 18%, holding the balance (Reuters, 29 Nov 2026)
- **AIRSTRIKES KILL AT LEAST 30 AT WEDDING AND MARKET** — Three Myanmar military airstrikes on Saturday killed at least 30 people, witnesses said; a wedding in Moe Bye was hit, killing 21, five of them children, and a market in Mrauk-U killed nine more (AFP, 29 Nov 2026)
- **TAIWAN VOTE SPLIT AS CHINA VOWS REUNIFICATION** — The ruling DPP doubled its local wins to 10 of 22 races, while the KMT kept Taipei; Beijing said on Sunday that no election result could stop reunification (Al Jazeera, 29 Nov 2026)
- **ZELENSKYY: 1,960 DRONES AND 1,600 BOMBS IN A WEEK** — President Zelenskyy said on Sunday that Russia launched 1,960 drones, more than 1,600 guided bombs and eight missiles at Ukraine in the past week, hitting substations in five regions (ANI, 29 Nov 2026)
- **BEACH BOYS CO-FOUNDER MIKE LOVE DIES AT 85** — Mike Love, who co-wrote and sang lead on "Surfin' USA" and "California Girls" and was the Beach Boys' longtime frontman, died on Saturday; he was 85 (Reuters / AP, 29 Nov 2026)
- **JORDAN CHURCH ATTACK TOLL RISES TO 10** — The death toll from last month's attack on a church in Karak rose to 10 on Sunday after another wounded victim died; three men were sentenced to death for the attack this month (AFP, 29 Nov 2026)

## Files

- `main.ts` — the entrypoint: checks `entry.png`, then copies it to `/output/entry.png`
- `entry.png` — the front-page image (1024x1024 PNG, under 1 MiB)
- `compose.py` — the script that drew the front page (the entry does not run it)
- `LICENSE` — MIT
