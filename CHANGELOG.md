# CHANGELOG

<!-- version list -->

## v1.18.1 (2026-12-29)

### 🐛 Bug Fixes

- Add awayinstantinteriormotion and awaystayinstantinteriormotion …
  ([#161](https://github.com/EHylands/QolsysController/pull/161),
  [`2aff017`](https://github.com/EHylands/QolsysController/commit/2aff017cb46deba1fb38412472fbaadca4387b7f))

- Fall back to IQ_PANEL_2_PLUS panel type on missing primary_product_type key
  ([`2429ec0`](https://github.com/EHylands/QolsysController/commit/2429ec097d3533c34027953340d362da03ea80fd))


## v1.18.0 (2026-12-24)

### 🐛 Bug Fixes

- Command-while-disconnected ([#151](https://github.com/EHylands/QolsysController/pull/151),
  [`7dc121f`](https://github.com/EHylands/QolsysController/commit/7dc121fbfa82beaf8036b8462068ffc4cc2f6ace))

- Keep MQTT bridge running when a command fails
  ([#148](https://github.com/EHylands/QolsysController/pull/148),
  [`4191e79`](https://github.com/EHylands/QolsysController/commit/4191e79d3b24afa11e3825f608f0811d796f9d63))

- Keep panel database in sync ([#144](https://github.com/EHylands/QolsysController/pull/144),
  [`ee0d0db`](https://github.com/EHylands/QolsysController/commit/ee0d0dbf6654e26398e57eceecab56e1c7b43590))

- Keep the controller running when the MQTT broker is down at startup
  ([#152](https://github.com/EHylands/QolsysController/pull/152),
  [`df1233a`](https://github.com/EHylands/QolsysController/commit/df1233aafb789466c2bfab8cdc1d49f52a8b0a98))

- Publish devices added after startup on the MQTT bridge
  ([#150](https://github.com/EHylands/QolsysController/pull/150),
  [`59ed283`](https://github.com/EHylands/QolsysController/commit/59ed283765e17ccd5e401d94997fb3037fa5136a))

- Publish the offline status before the built-in MQTT broker stops
  ([#157](https://github.com/EHylands/QolsysController/pull/157),
  [`830d6f2`](https://github.com/EHylands/QolsysController/commit/830d6f2d306a919e45c4abef27c7e117e39e407e))

- Refactor table class attributes ([#146](https://github.com/EHylands/QolsysController/pull/146),
  [`8967c46`](https://github.com/EHylands/QolsysController/commit/8967c4649aaf21bd504566393114392cea6a0230))

- Report commands refused by the panel as failures
  ([#149](https://github.com/EHylands/QolsysController/pull/149),
  [`5ae9afe`](https://github.com/EHylands/QolsysController/commit/5ae9afe474dccde86eb360b89657993c4d1057bd))

- Sort scenes by number instead of as text
  ([#156](https://github.com/EHylands/QolsysController/pull/156),
  [`c3a6562`](https://github.com/EHylands/QolsysController/commit/c3a65621d52ef0de931dfaefb767f21713d81761))

- Sort zones by number instead of as text
  ([#155](https://github.com/EHylands/QolsysController/pull/155),
  [`f40bb8c`](https://github.com/EHylands/QolsysController/commit/f40bb8c30352e1fc77081326a31c52554a921537))

### ✨ Features

- Add TLS certificate verification for an external MQTT broker
  ([#153](https://github.com/EHylands/QolsysController/pull/153),
  [`7aaa2c3`](https://github.com/EHylands/QolsysController/commit/7aaa2c34352a49f751b8810d11d658ac6ceafff7))

### ♻️ Refactoring

- Database helpers ([#145](https://github.com/EHylands/QolsysController/pull/145),
  [`6155e6b`](https://github.com/EHylands/QolsysController/commit/6155e6b78992eba7fc2c034688d1ea5248895085))

- Iq2meid parsing ([#147](https://github.com/EHylands/QolsysController/pull/147),
  [`bbf65cd`](https://github.com/EHylands/QolsysController/commit/bbf65cd088cbb3d4d10de06be9959b48548168d0))

### ✅ Testing

- Fix bridge startup test that failed on slow machines
  ([#154](https://github.com/EHylands/QolsysController/pull/154),
  [`9ec8536`](https://github.com/EHylands/QolsysController/commit/9ec8536e49b7e989ecbff77823dfce9ce7ba9b29))


## v1.17.0 (2026-12-24)

### 🐛 Bug Fixes

- Correct panel settings, pairing_resume and bridge reconnect delay
  ([#143](https://github.com/EHylands/QolsysController/pull/143),
  [`4340c0e`](https://github.com/EHylands/QolsysController/commit/4340c0e215e552e6a097d56c650645262fe24c76))

- Keep controller running on unexpected panel messages
  ([#141](https://github.com/EHylands/QolsysController/pull/141),
  [`c36a709`](https://github.com/EHylands/QolsysController/commit/c36a7092247ab78dd0f72cfb40d2bfd7dbf69bee))

- Stop controller cleanly while reconnecting
  ([#142](https://github.com/EHylands/QolsysController/pull/142),
  [`679c26b`](https://github.com/EHylands/QolsysController/commit/679c26b095d06d49cde30c9ec3f6b8adc7232319))

### ✨ Features

- Enforce 0600 permissions on private keys and users.conf
  ([#140](https://github.com/EHylands/QolsysController/pull/140),
  [`c7ff2d6`](https://github.com/EHylands/QolsysController/commit/c7ff2d6b3e30d448d8b8ca3f16c1c19662209c34))


## v1.16.0 (2026-12-20)

### ✨ Features

- Notify automation devices of live Z-Wave history rows
  ([#139](https://github.com/EHylands/QolsysController/pull/139),
  [`ca36631`](https://github.com/EHylands/QolsysController/commit/ca36631c4f1d15d25426e5c99145be74debae6df))


## v1.15.0 (2026-12-20)

### ✨ Features

- Z-Wave notification service ([#135](https://github.com/EHylands/QolsysController/pull/135),
  [`6f15aae`](https://github.com/EHylands/QolsysController/commit/6f15aaed02255409644a135be74f63633942ebb7))


## v1.14.1 (2026-12-18)

### 🐛 Bug Fixes

- **mqtt-bridge**: Handle zone bypass errors and correct arm options
  ([#138](https://github.com/EHylands/QolsysController/pull/138),
  [`1785fff`](https://github.com/EHylands/QolsysController/commit/1785fffaede2e751383e6243c6ab2d82797e3869))


## v1.14.0 (2026-12-17)

### 🐛 Bug Fixes

- Add IQ Hub panel type (rk68_qls_cnt)
  ([#131](https://github.com/EHylands/QolsysController/pull/131),
  [`24f0861`](https://github.com/EHylands/QolsysController/commit/24f0861da6dd6da2a2dd3e0cd183f4cf31228550))

- Log partially received pairing data on error and timeout
  ([#133](https://github.com/EHylands/QolsysController/pull/133),
  [`b40e3f6`](https://github.com/EHylands/QolsysController/commit/b40e3f6c34a81b552afb6e71de5de5604d7d914a))

### 🧹 Chores

- **deps**: Update cryptography requirement from <=51.0.0,>=44.0.1 to >=44.0.1,<=51.0.1
  ([#129](https://github.com/EHylands/QolsysController/pull/129),
  [`aef1407`](https://github.com/EHylands/QolsysController/commit/aef140706150ce74fb2dbbf3e8b306605374d89e))

### ✨ Features

- Z-Wave shade support ([#128](https://github.com/EHylands/QolsysController/pull/128),
  [`5f8cee0`](https://github.com/EHylands/QolsysController/commit/5f8cee0ee1b6d784cb6b29d0f28c1ae9b4d62c29))


## v1.13.4 (2026-12-13)

### 🐛 Bug Fixes

- Don't stop the controller on reconnect during an activre alarm
  ([#125](https://github.com/EHylands/QolsysController/pull/125),
  [`f624482`](https://github.com/EHylands/QolsysController/commit/f62448260a730eb184454dd52dc3e5ea89497f86))

### 🧹 Chores

- **deps**: Update cryptography requirement from <=50.0.2,>=44.0.1 to >=44.0.1,<=51.0.0
  ([#126](https://github.com/EHylands/QolsysController/pull/126),
  [`0d1a5d2`](https://github.com/EHylands/QolsysController/commit/0d1a5d2f4172be544c461f857287220303dfc3f4))


## v1.13.3 (2026-11-17)

### 🐛 Bug Fixes

- Report zones unavailable instead of misleading open/closed states
  ([#122](https://github.com/EHylands/QolsysController/pull/122),
  [`e829f1d`](https://github.com/EHylands/QolsysController/commit/e829f1d6fd21f3a5c44d9b346373a372993ae88e))

### 🤖 Continuous Integration

- List beta PR titles in beta release notes
  ([#123](https://github.com/EHylands/QolsysController/pull/123),
  [`e777ba1`](https://github.com/EHylands/QolsysController/commit/e777ba14a1b699c0e36bc727f1aaa289d31ae82a))


## v1.13.2 (2026-11-10)

### 🐛 Bug Fixes

- Use panel status for Z-Wave valve state and correct command polarity
  ([#117](https://github.com/EHylands/QolsysController/pull/117),
  [`1c03f36`](https://github.com/EHylands/QolsysController/commit/1c03f3632ce44a4989b5908913a56fe0db69d1c4))

### 🤖 Continuous Integration

- Keep beta numbering across dev rebuilds
  ([#118](https://github.com/EHylands/QolsysController/pull/118),
  [`cb201da`](https://github.com/EHylands/QolsysController/commit/cb201da8323f755d4c37a11e6cf46ad75ebe9c29))

- Rebuild dev at the start of every beta build
  ([#119](https://github.com/EHylands/QolsysController/pull/119),
  [`26976ec`](https://github.com/EHylands/QolsysController/commit/26976ecd3b17e26aa82082265bded2d5d6211196))

- Shorten rebuild job names ([#120](https://github.com/EHylands/QolsysController/pull/120),
  [`50666d6`](https://github.com/EHylands/QolsysController/commit/50666d6abcb66271625275e297f81a2b1ad9c53b))


## v1.13.1 (2026-11-09)

### 🐛 Bug Fixes

- Default MQTT QoS back to 0 and harden the setting
  ([#113](https://github.com/EHylands/QolsysController/pull/113),
  [`d62715e`](https://github.com/EHylands/QolsysController/commit/d62715e2cb0da58ff9536f41a107e3cf55f5082a))

- Harden the Z-Wave meter refresh loop
  ([#114](https://github.com/EHylands/QolsysController/pull/114),
  [`b7c47fe`](https://github.com/EHylands/QolsysController/commit/b7c47fe286a544940d8f923dd6cb60a8418cfc04))

- Report panel offline and stop cleanly after fatal errors
  ([#112](https://github.com/EHylands/QolsysController/pull/112),
  [`de85c44`](https://github.com/EHylands/QolsysController/commit/de85c44600557f19cd804283132a9d13298e87a6))

- Treat CO and freeze zones as safety zones
  ([#115](https://github.com/EHylands/QolsysController/pull/115),
  [`b2b2ce2`](https://github.com/EHylands/QolsysController/commit/b2b2ce2648503fc75f98a334331f4c653e823122))


## v1.13.0 (2026-11-08)

### 🐛 Bug Fixes

- Don't reconnect when a Z-Wave meter refresh times out
  ([#110](https://github.com/EHylands/QolsysController/pull/110),
  [`8055a4f`](https://github.com/EHylands/QolsysController/commit/8055a4f8860ae4c2306c91e1143a65eb0f57468d))

### 🧹 Chores

- Make panel unavailability deterministic on reconnect
  ([#109](https://github.com/EHylands/QolsysController/pull/109),
  [`84f9752`](https://github.com/EHylands/QolsysController/commit/84f97520a33d09cb954c7d9fc506d263496535ff))

### ✨ Features

- Make MQTT QoS configurable and default to QoS 1
  ([#111](https://github.com/EHylands/QolsysController/pull/111),
  [`5af7ff5`](https://github.com/EHylands/QolsysController/commit/5af7ff504f08160216501df773bf63752e6b747e))


## v1.12.8 (2026-11-07)

### 🐛 Bug Fixes

- Reconnect when an in-flight command fails during MQTT disconnect
  ([#108](https://github.com/EHylands/QolsysController/pull/108),
  [`8111f9a`](https://github.com/EHylands/QolsysController/commit/8111f9a88c4a8e9d85aeda9b9a43265a3a28b391))


## v1.12.7 (2026-11-05)

### 🐛 Bug Fixes

- Correct zone is_on status mapping ([#107](https://github.com/EHylands/QolsysController/pull/107),
  [`0714592`](https://github.com/EHylands/QolsysController/commit/07145920689a94fc42c61829f6a7987bdde4b729))


## v1.12.6 (2026-10-29)

### 🐛 Bug Fixes

- Add zone is_on and is_trouble properties based on zone status
  ([#104](https://github.com/EHylands/QolsysController/pull/104),
  [`834e50d`](https://github.com/EHylands/QolsysController/commit/834e50dea8d8c23e87c7fbbf6c3279e86dcaa1c1))


## v1.12.5 (2026-10-22)

### 🐛 Bug Fixes

- Add garageTilt2 to zone sensor groups
  ([#102](https://github.com/EHylands/QolsysController/pull/102),
  [`23e4d02`](https://github.com/EHylands/QolsysController/commit/23e4d02e6f233a57f00d654638d9dfdba49d49d3))

### 🤖 Continuous Integration

- Clarify DEV beta-add job name
  ([`619fcee`](https://github.com/EHylands/QolsysController/commit/619fcee92e7e395237a6bf81e22f39166a26f56d))

- Trim redundant sentence from dev-block-pr comment
  ([`d948f00`](https://github.com/EHylands/QolsysController/commit/d948f00fcdabe2ad2543250c39a1903e014bf4a7))


## v1.12.4 (2026-10-21)

### 🐛 Bug Fixes

- Add z-wave thermostat operating state when supported by device and panel
  ([#100](https://github.com/EHylands/QolsysController/pull/100),
  [`4921fad`](https://github.com/EHylands/QolsysController/commit/4921fad707ec0ca4bac13827135f414b31eb0fb4))

### 🧹 Chores

- Switch to feature main ([#96](https://github.com/EHylands/QolsysController/pull/96),
  [`03d21d6`](https://github.com/EHylands/QolsysController/commit/03d21d6f3b0e6e7d3b7048ef301f270e040d2245))

### 🤖 Continuous Integration

- Add beta-del-dev (label removed → rebuild dev), rename beta-to-dev → beta-add-dev
  ([`2c7e169`](https://github.com/EHylands/QolsysController/commit/2c7e169c85ae70b3af01d43206a25e67459350b2))

- Add dev rebuild (reset + re-merge betas) and beta-label cleanup
  ([`405ce94`](https://github.com/EHylands/QolsysController/commit/405ce94adead4f3ff5cc1e10cc9d6e9a52c058b2))

- Drop redundant reset-dev.yml (rebuild-dev covers the reset)
  ([`3b26525`](https://github.com/EHylands/QolsysController/commit/3b2652549b52c363e7271b8c92add10324a45803))

- Lint PR titles into main as conventional commits
  ([`5a9e604`](https://github.com/EHylands/QolsysController/commit/5a9e604f5d17d87663bd9b55c52c9db3fb013b0c))

- Rebuild dev on merge-to-main + guard PRs into/out of dev
  ([`c8f950e`](https://github.com/EHylands/QolsysController/commit/c8f950e4f92397db1ffe0abdf5c036124d51446c))

- Rename workflows to <branch>-<action> convention
  ([`ec12dc2`](https://github.com/EHylands/QolsysController/commit/ec12dc2d8be74dbe3a37b00786b7f34e948df194))

- Render pytest results as a summary table on the Actions run page
  ([`344f7bc`](https://github.com/EHylands/QolsysController/commit/344f7bc9c96b58f51c2d4d2992cc172b4c3385d6))

- Ruff inline annotations + release summary on the run page
  ([`d3d552d`](https://github.com/EHylands/QolsysController/commit/d3d552da41d5828d1fd6a94f5d151f4e73dd546d))

- Standardize workflow display names to DEV -/MAIN - prefixes
  ([`04c69a7`](https://github.com/EHylands/QolsysController/commit/04c69a740f9f7b60d69bdc4fe5a0ac220a777eba))

- Tweak DEV beta-label workflow display names
  ([`018f7cc`](https://github.com/EHylands/QolsysController/commit/018f7cc666127a20d841db36247b1ca18b126d0a))


## v1.12.3 (2026-10-20)

### 🐛 Bug Fixes

- 86 z wave door lock iq panel 2 commands silently dropped as already locked no lockingunlocking
  state jammed never reported ([#87](https://github.com/EHylands/QolsysController/pull/87),
  [`b7cd0df`](https://github.com/EHylands/QolsysController/commit/b7cd0dfb4a74f45424a6e29b7bd072ac95537c71))

- Add partition force arm command
  ([`7b12776`](https://github.com/EHylands/QolsysController/commit/7b127761f6a00aeee433eb2fcef5b4e8930aecb5))

- Update z-wave thermostat service and outlet service
  ([#87](https://github.com/EHylands/QolsysController/pull/87),
  [`b7cd0df`](https://github.com/EHylands/QolsysController/commit/b7cd0dfb4a74f45424a6e29b7bd072ac95537c71))

### 🤖 Continuous Integration

- Add emoji section headings to changelog and release notes
  ([#81](https://github.com/EHylands/QolsysController/pull/81),
  [`5c3de13`](https://github.com/EHylands/QolsysController/commit/5c3de131c28c2e87e562a32be76cbae658a6a6b1))

- Add label-driven PR workflows, drop sync-dev back-merge
  ([#91](https://github.com/EHylands/QolsysController/pull/91),
  [`c2f7cef`](https://github.com/EHylands/QolsysController/commit/c2f7cefb29f429ce8ad76850b288225dc13d1fe3))

- Add local pre-push hook mirroring CI checks
  ([#88](https://github.com/EHylands/QolsysController/pull/88),
  [`76644d6`](https://github.com/EHylands/QolsysController/commit/76644d6fa143c6034e62b9b6a14a0a07fdaa06d5))

- Auto back-merge main into dev after a stable release
  ([#83](https://github.com/EHylands/QolsysController/pull/83),
  [`4cbc91c`](https://github.com/EHylands/QolsysController/commit/4cbc91c4c8b375c95219dfec3bcb6f45af003a2b))

- Revert release process to feature → dev → main
  ([#93](https://github.com/EHylands/QolsysController/pull/93),
  [`1374fe8`](https://github.com/EHylands/QolsysController/commit/1374fe873ca998a6cf8ad09b12de22b513add77b))

- Split CI from release and add dev beta track
  ([#81](https://github.com/EHylands/QolsysController/pull/81),
  [`5c3de13`](https://github.com/EHylands/QolsysController/commit/5c3de131c28c2e87e562a32be76cbae658a6a6b1))

- Switch to feature->main model (block dev->main, drop sync-dev)
  ([#90](https://github.com/EHylands/QolsysController/pull/90),
  [`ef3e38b`](https://github.com/EHylands/QolsysController/commit/ef3e38b98c620f1e19c288962425720cb9e03b7e))


## v1.12.3-beta.2 (2026-10-18)

### 🐛 Bug Fixes

- Add partition force arm command
  ([`320e402`](https://github.com/EHylands/QolsysController/commit/320e4028bf75d762befb6597537eca147bae008f))

### 🤖 Continuous Integration

- Add local pre-push hook mirroring CI checks
  ([#88](https://github.com/EHylands/QolsysController/pull/88),
  [`76644d6`](https://github.com/EHylands/QolsysController/commit/76644d6fa143c6034e62b9b6a14a0a07fdaa06d5))

- Auto back-merge main into dev after a stable release
  ([#83](https://github.com/EHylands/QolsysController/pull/83),
  [`4cbc91c`](https://github.com/EHylands/QolsysController/commit/4cbc91c4c8b375c95219dfec3bcb6f45af003a2b))


## v1.12.3-beta.1 (2026-10-17)

### 🐛 Bug Fixes

- 86 z wave door lock iq panel 2 commands silently dropped as already locked no lockingunlocking
  state jammed never reported ([#87](https://github.com/EHylands/QolsysController/pull/87),
  [`1001ba7`](https://github.com/EHylands/QolsysController/commit/1001ba724b2eb0c18828ea5751e2e1d56337470f))

- Update z-wave thermostat service and outlet service
  ([#87](https://github.com/EHylands/QolsysController/pull/87),
  [`1001ba7`](https://github.com/EHylands/QolsysController/commit/1001ba724b2eb0c18828ea5751e2e1d56337470f))

### 🤖 Continuous Integration

- Add emoji section headings to changelog and release notes
  ([#81](https://github.com/EHylands/QolsysController/pull/81),
  [`5c3de13`](https://github.com/EHylands/QolsysController/commit/5c3de131c28c2e87e562a32be76cbae658a6a6b1))

- Auto back-merge main into dev after a stable release
  ([#85](https://github.com/EHylands/QolsysController/pull/85),
  [`457543a`](https://github.com/EHylands/QolsysController/commit/457543ac770ddd7066b14569fc90decc67ed7683))

- Auto back-merge main into dev after a stable release
  ([#84](https://github.com/EHylands/QolsysController/pull/84),
  [`1cde269`](https://github.com/EHylands/QolsysController/commit/1cde269f58497a48fdd17b0ad7d2ef507daae193))

- Split CI from release and add dev beta track
  ([#81](https://github.com/EHylands/QolsysController/pull/81),
  [`5c3de13`](https://github.com/EHylands/QolsysController/commit/5c3de131c28c2e87e562a32be76cbae658a6a6b1))

### 📝 Documentation

- Mark Alarm.com thermostat as supported in README
  ([#82](https://github.com/EHylands/QolsysController/pull/82),
  [`a3b7bb1`](https://github.com/EHylands/QolsysController/commit/a3b7bb1e0da1640ac11a14b669e7ceb91b5434e7))


## v1.12.2 (2026-10-16)

### Bug Fixes

- Remove premature Z-Wave thermostat service values on IQ2+ panels
  ([`a1f70ef`](https://github.com/EHylands/QolsysController/commit/a1f70ef27ad686fcb54beef37c28ce6b133412d9))

- Remove premature Z-Wave thermostat service values on IQ2+ panels
  ([`11bb92e`](https://github.com/EHylands/QolsysController/commit/11bb92e36b9ebe9e20dcb54e0ad74f4108ba3ae4))

### Chores

- Update test
  ([`b5920f2`](https://github.com/EHylands/QolsysController/commit/b5920f28088a6b48358c45e9763a8699f189297a))


## v1.12.1 (2026-10-12)

### Bug Fixes

- Add ip camera log information
  ([`aead461`](https://github.com/EHylands/QolsysController/commit/aead461d2e0e8ff9ba37cc479a90b37327ef542c))


## v1.12.0 (2026-10-12)

### Features

- Add ip camera motion and press notifications
  ([`d675c0a`](https://github.com/EHylands/QolsysController/commit/d675c0ac2a41c0e56bac18a708cc1fd790701fbc))


## v1.11.3 (2026-10-12)

### Bug Fixes

- Add thermostat_mode_bitmask debug information
  ([`ee77b71`](https://github.com/EHylands/QolsysController/commit/ee77b711eec9f59ffb18877965f53b97061b45d6))


## v1.11.2 (2026-10-12)

### Bug Fixes

- Add extras field to automation device dict
  ([`9e8f986`](https://github.com/EHylands/QolsysController/commit/9e8f98648d907e380586f16b2144eff690fe0754))


## v1.11.1 (2026-10-12)

### Bug Fixes

- Ip camera list
  ([`a8567b0`](https://github.com/EHylands/QolsysController/commit/a8567b0f2ff428e1d2a05902bfac107213cb0a3a))

### Documentation

- Use .data in the snapshot example ([#78](https://github.com/EHylands/QolsysController/pull/78),
  [`0c43b55`](https://github.com/EHylands/QolsysController/commit/0c43b55909105ce118e79d2c4c550695f0711df2))


## v1.11.0 (2026-10-10)

### Documentation

- Mark Alarm.com thermostat as supported in README
  ([#76](https://github.com/EHylands/QolsysController/pull/76),
  [`9dec41b`](https://github.com/EHylands/QolsysController/commit/9dec41bda587acdb1700611b67f9300d7cd4e025))

### Features

- Add camera picture snapshot from main panel
  ([#77](https://github.com/EHylands/QolsysController/pull/77),
  [`6bbdace`](https://github.com/EHylands/QolsysController/commit/6bbdace4e1a8c2755e7419e5c4af7cf29f32e1e1))

- **camera**: Add local panel camera snapshots
  ([#77](https://github.com/EHylands/QolsysController/pull/77),
  [`6bbdace`](https://github.com/EHylands/QolsysController/commit/6bbdace4e1a8c2755e7419e5c4af7cf29f32e1e1))


## v1.10.0 (2026-10-07)

### Features

- Support Python 3.12 and 3.13 ([#74](https://github.com/EHylands/QolsysController/pull/74),
  [`5caba53`](https://github.com/EHylands/QolsysController/commit/5caba535bc19b52105b72a7b56983090b8120f69))


## v1.9.13 (2026-10-06)

### Bug Fixes

- Adc_fan_mode on = 3
  ([`17e69c1`](https://github.com/EHylands/QolsysController/commit/17e69c138ed3f59706d5ed278a2a50e54cc4aaa5))


## v1.9.12 (2026-10-05)

### Bug Fixes

- Adc thermostat service
  ([`cfaf5f2`](https://github.com/EHylands/QolsysController/commit/cfaf5f2d9b229a2ec36f0ec2f9c73f6fb61ed922))

- Adc virtual device command
  ([`29cbd85`](https://github.com/EHylands/QolsysController/commit/29cbd85d68ede8f69caf974b7a7d51ab954489d1))

### Chores

- **deps**: Update cryptography requirement
  ([#73](https://github.com/EHylands/QolsysController/pull/73),
  [`414e74a`](https://github.com/EHylands/QolsysController/commit/414e74a16b180c06bf1f703c0077a95f1ca96a98))


## v1.9.11 (2026-10-02)

### Bug Fixes

- Adc thermostat set temperature
  ([`13abc9b`](https://github.com/EHylands/QolsysController/commit/13abc9b9f5817c526199c8b62b12e206111fce65))

### Chores

- Update status badge
  ([`065e757`](https://github.com/EHylands/QolsysController/commit/065e7573a5326e1ac15d289986c7030b6dce1ce7))


## v1.9.10 (2026-10-01)

### Bug Fixes

- Adc thermostat service fan_mode, heat and cool setpoint
  ([`3f420ff`](https://github.com/EHylands/QolsysController/commit/3f420ff4dcdea0ded17b0517bf5f79ed9994673c))


## v1.9.9 (2026-10-01)

### Bug Fixes

- Adc thermostat service fan_mode, heat and cool setpoint
  ([`70beb42`](https://github.com/EHylands/QolsysController/commit/70beb4257a727414823a78002c7b28a87de83248))

### Chores

- Ci-cd
  ([`abd06fe`](https://github.com/EHylands/QolsysController/commit/abd06fe3793ba54add052320c71657a0dc3cfa85))

- Ci-cd
  ([`007dffb`](https://github.com/EHylands/QolsysController/commit/007dffbe6b6a32985eea9a9114bda463df602a93))


## v1.9.8 (2026-09-30)

### Bug Fixes

- Add adc thermostat service default hvac_modes array
  ([`b90d232`](https://github.com/EHylands/QolsysController/commit/b90d2329afce14e35d442c394ea0459c9665126c))


## v1.9.7 (2026-09-29)

### Bug Fixes

- Set the zwave thermostat value preemptively on iq2+ panels
  ([`c526823`](https://github.com/EHylands/QolsysController/commit/c5268235091f5a9bf3f53f7e8de1cd2605a428b5))


## v1.9.6 (2026-09-29)

### Bug Fixes

- Iq panel 2+ zwave thermostat command report
  ([`827ac33`](https://github.com/EHylands/QolsysController/commit/827ac33f05cd092f56fe22b5364b17e9be22ddad))


## v1.9.5 (2026-09-28)

### Bug Fixes

- Adc thermostat enum
  ([`a3e96aa`](https://github.com/EHylands/QolsysController/commit/a3e96aaa65b77b5d6da5b14a2db0c7be13837dce))

- Adc thermostat enums
  ([`5eefcc8`](https://github.com/EHylands/QolsysController/commit/5eefcc82c09823cc740b8e1194420a9f82ea3eb8))

- Adc thermostat mode
  ([`c16bb21`](https://github.com/EHylands/QolsysController/commit/c16bb21a6d11385b824e63f5689e35914d1a5cab))

- Adc thermostate enums
  ([`173878a`](https://github.com/EHylands/QolsysController/commit/173878a3e2a6d82e584284ae31d52fe1415e41d4))


## v1.9.4 (2026-09-28)

### Bug Fixes

- Debug information for adc thermostat
  ([`456b425`](https://github.com/EHylands/QolsysController/commit/456b425ccf5889579fe24e884e62ce290ed58d7f))


## v1.9.3 (2026-09-28)

### Bug Fixes

- Adc thermostat service vdState
  ([`ba6ee60`](https://github.com/EHylands/QolsysController/commit/ba6ee60efc917f2ab9cab0d54764bec3133382bb))

### Chores

- Tags.yaml
  ([`588e982`](https://github.com/EHylands/QolsysController/commit/588e982b171b876243861f6031ac5bf66aa80f40))

- Update tags.yaml
  ([`76c4350`](https://github.com/EHylands/QolsysController/commit/76c4350e80b218338b76b92548a672fb110dcf84))

- **deps**: Bump python-semantic-release from 10.6.2 to 10.7.0
  ([#72](https://github.com/EHylands/QolsysController/pull/72),
  [`41cfc96`](https://github.com/EHylands/QolsysController/commit/41cfc96269eff2fd587eed9686aa457d71749040))


## v1.9.2 (2026-09-27)

### Bug Fixes

- Circular adc automation device import
  ([`0162dab`](https://github.com/EHylands/QolsysController/commit/0162dab65b331718fa5949b697e64e2d165cc467))

- Circular import ADC automation device
  ([`a1214a4`](https://github.com/EHylands/QolsysController/commit/a1214a4e4adc9f57a51dc2eb2b7f7517110514e9))

### Chores

- **deps**: Bump gitpython from 3.1.61 to 3.1.62
  ([#71](https://github.com/EHylands/QolsysController/pull/71),
  [`d2da2c0`](https://github.com/EHylands/QolsysController/commit/d2da2c054463362ffcb4776218796832512d3a1e))


## v1.9.1 (2026-09-27)

### Bug Fixes

- Adc thermostat enum
  ([`54f1696`](https://github.com/EHylands/QolsysController/commit/54f1696df01ce3c8f06abcc81d6f68977b5e6b8c))


## v1.9.0 (2026-09-26)

### Features

- Adc thermostat function name
  ([`0f6ff95`](https://github.com/EHylands/QolsysController/commit/0f6ff95c2f4aaf22f0e33ebec2f8e5638b278b7d))


## v1.8.15 (2026-09-26)

### Bug Fixes

- Thermostate stale issue
  ([`b02c433`](https://github.com/EHylands/QolsysController/commit/b02c433658df82d15d6406af40b11a7d9fd0ead9))


## v1.8.14 (2026-09-26)

### Bug Fixes

- Handle list values in HVAC mode bitmask parsing
  ([`80e0e25`](https://github.com/EHylands/QolsysController/commit/80e0e25f048405d7e5234ae3610e173d15a12322))

- Handle list values in HVAC mode bitmask parsing
  ([`92ef8b1`](https://github.com/EHylands/QolsysController/commit/92ef8b18bc647aaef807bd26068d6b51c0d9e110))


## v1.8.13 (2026-09-26)

### Bug Fixes

- Zwave device battery level value
  ([`108f577`](https://github.com/EHylands/QolsysController/commit/108f577490575748d1a873f6c8574590066d497a))


## v1.8.12 (2026-09-24)

### Bug Fixes

- Remove central scene double report
  ([`baa8611`](https://github.com/EHylands/QolsysController/commit/baa861127a4de7785b7dd65f5cbe5e024f8babf7))


## v1.8.11 (2026-09-23)

### Bug Fixes

- Central scene service
  ([`36029f0`](https://github.com/EHylands/QolsysController/commit/36029f0cf7eea9e8ce3182d8f77d5429607a9c75))


## v1.8.10 (2026-09-22)

### Bug Fixes

- Central_scene_supported_get to 0x01
  ([`5504e35`](https://github.com/EHylands/QolsysController/commit/5504e3505b349034d1dd40bf7e2678c30c450e6a))


## v1.8.9 (2026-09-22)

### Bug Fixes

- Adding central service to root endpoint
  ([`71e2538`](https://github.com/EHylands/QolsysController/commit/71e253819876fc20cee1c1916c7470322bc91e5c))


## v1.8.8 (2026-09-21)

### Bug Fixes

- Adding central scene service support
  ([`c7062fa`](https://github.com/EHylands/QolsysController/commit/c7062fa0585db4ba3d232aa9c8459aabb7e85522))

- Central scene service
  ([`3908ada`](https://github.com/EHylands/QolsysController/commit/3908ada73528d5795eb4cc79a4fa3ed6c233e173))


## v1.8.7 (2026-09-20)

### Bug Fixes

- Adc service regression
  ([`3087745`](https://github.com/EHylands/QolsysController/commit/3087745065fb522ce0aebcaa4b9bc0c4c40750e5))

### Chores

- Adc cover service
  ([`4e08521`](https://github.com/EHylands/QolsysController/commit/4e0852129e1c5888c0367b47d10a99f4cf40da72))

- Adc light service
  ([`af0000b`](https://github.com/EHylands/QolsysController/commit/af0000ba8127ee6a2205eecb9e14c8b3cfdaad06))


## v1.8.6 (2026-09-19)

### Bug Fixes

- Light service raw update is_on
  ([`ef9f7b6`](https://github.com/EHylands/QolsysController/commit/ef9f7b6194fdb85a1bbd16bdc48612800c34ab55))


## v1.8.5 (2026-09-18)

### Bug Fixes

- Multilevel typo
  ([`40507c7`](https://github.com/EHylands/QolsysController/commit/40507c7b95a1040afc3577f2fb363e65ff92b0e6))

- Mypy
  ([`2253816`](https://github.com/EHylands/QolsysController/commit/22538168b762a59192e3aacb5a45f078eb86f17d))

- Parse_26 command
  ([`68eaad2`](https://github.com/EHylands/QolsysController/commit/68eaad282be5b6c5f9ee96aa8f7841f752f2e4cf))

- Ruff
  ([`77f5c45`](https://github.com/EHylands/QolsysController/commit/77f5c453ac43afb84a61221e3762a8edda7e6c48))

- Ruff
  ([`7214a2e`](https://github.com/EHylands/QolsysController/commit/7214a2ee5b6accc705706a48ad20e3f658865374))

- Ruff
  ([`0b2d1a2`](https://github.com/EHylands/QolsysController/commit/0b2d1a27d1b777931ccaf04e638386e81e096f32))

- Ruff
  ([`531275b`](https://github.com/EHylands/QolsysController/commit/531275b0ae748d3a94edd2a046b985c46e2d491b))

### Chores

- Raw update light_service on 0x25 command
  ([`1dfa291`](https://github.com/EHylands/QolsysController/commit/1dfa2910147963c078d9eb425abea867a9388434))

- Remove guard
  ([`cad5447`](https://github.com/EHylands/QolsysController/commit/cad5447e44b919c58fae4223b142788b99abd0af))

- Remove reference to is_main_endpoint service
  ([`a146bcc`](https://github.com/EHylands/QolsysController/commit/a146bcc5909aceeb66026b1030d37a445f3f3d84))


## v1.8.4 (2026-09-17)

### Bug Fixes

- Only update zwave device on default endpoint
  ([`180c0e4`](https://github.com/EHylands/QolsysController/commit/180c0e41a33338c78fd1a0f3af6b59435e634285))

### Chores

- Add device end_point property
  ([`06fa860`](https://github.com/EHylands/QolsysController/commit/06fa86089b82a34f2198ec137c8dd82330df5c7a))

- Add end_point property to automation device
  ([`6582f6e`](https://github.com/EHylands/QolsysController/commit/6582f6ebc3268a1c8f544c4f7cbaf874fc1ff61b))

- Add is_main_endpoint_servicd
  ([`4d21de7`](https://github.com/EHylands/QolsysController/commit/4d21de746c8e61a11cff14775c71c979b601b09d))

- Add is_main_endpoint_service
  ([`b53cbda`](https://github.com/EHylands/QolsysController/commit/b53cbda92b0394bd742d8b779eed177f4649d55a))

- Add is_main_endpoint_service
  ([`d6ba71f`](https://github.com/EHylands/QolsysController/commit/d6ba71f35c7c45f164d0d2ca71ff46da8f86d2f3))

- Add is_main_endpoint_service service property
  ([`0557d3c`](https://github.com/EHylands/QolsysController/commit/0557d3c0bc87888ac5cf2a63c31ef82946a03a51))

- Add service is_main_endpoint_service property
  ([`c500f1f`](https://github.com/EHylands/QolsysController/commit/c500f1fd72fd8b0038c2334757dcaed2fe085e59))


## v1.8.3 (2026-09-17)

### Bug Fixes

- Add outlet service to binary switch command
  ([`e6b090f`](https://github.com/EHylands/QolsysController/commit/e6b090f615cc0ef11604c623d325ba7b9bd847ce))

- Ouletservice zwave
  ([`ff81834`](https://github.com/EHylands/QolsysController/commit/ff818349c8d7e05686a20ef02a4ba04658522416))


## v1.8.2 (2026-09-16)

### Bug Fixes

- Update available services for zwave binary switch
  ([`fc273bb`](https://github.com/EHylands/QolsysController/commit/fc273bbaefdceadc6ceabc7802a8b66386840aa8))


## v1.8.1 (2026-09-16)

### Bug Fixes

- Parse zwave multi channel details
  ([`28f0914`](https://github.com/EHylands/QolsysController/commit/28f0914b925970984ef0dafae6ccaa59e3bd3b5f))

### Chores

- Add multi_channel_details property
  ([`b855cd3`](https://github.com/EHylands/QolsysController/commit/b855cd386795c1ffb81a260d005c7a1c5bafd946))

- Multi channel details
  ([`fc74006`](https://github.com/EHylands/QolsysController/commit/fc74006d9e9fb32efbab3998b83199efc4d463a4))

- Multi channel endpoint
  ([`63fd771`](https://github.com/EHylands/QolsysController/commit/63fd7710f517f140810cac6def8f5829786d2fa6))

- Multi channel endpoint
  ([`3106d6d`](https://github.com/EHylands/QolsysController/commit/3106d6d44fa7419b7cf1778c8501c2818eed0f3c))

- Multi channel endpoint
  ([`f7e3daf`](https://github.com/EHylands/QolsysController/commit/f7e3daf4ee914edf0c127c76af041ee7f1b26c3d))

- Parse multi channel details
  ([`9f7f5a2`](https://github.com/EHylands/QolsysController/commit/9f7f5a2fb8ca51c5dfc9eca36e8a86f55c01c598))


## v1.8.0 (2026-09-12)

### Features

- Add change_master_volume_level and change_doorbell_volume_level commands
  ([`3cd48d4`](https://github.com/EHylands/QolsysController/commit/3cd48d4030efecd304185d87f6c9164d29474387))


## v1.7.2 (2026-09-10)

### Bug Fixes

- Adding yale_auth_ids and ime_data table
  ([`1b664f3`](https://github.com/EHylands/QolsysController/commit/1b664f311b3865e128db9e671b19d18d399567e3))

### Chores

- **deps**: Bump gitpython from 3.1.43 to 3.1.58
  ([#64](https://github.com/EHylands/QolsysController/pull/64),
  [`22f9f6f`](https://github.com/EHylands/QolsysController/commit/22f9f6f0f9aa60058ecef8aae55e48631e4444de))

- **deps**: Bump gitpython from 3.1.58 to 3.1.60
  ([#66](https://github.com/EHylands/QolsysController/pull/66),
  [`6fbb918`](https://github.com/EHylands/QolsysController/commit/6fbb918a79255af25f404637949afb66128c1969))

- **deps**: Bump gitpython from 3.1.60 to 3.1.61
  ([#68](https://github.com/EHylands/QolsysController/pull/68),
  [`9c54bd8`](https://github.com/EHylands/QolsysController/commit/9c54bd8effadb601b36484260a7e5b0982d3d736))

- **deps**: Bump python-semantic-release from 10.6.1 to 10.6.2
  ([#67](https://github.com/EHylands/QolsysController/pull/67),
  [`86d435d`](https://github.com/EHylands/QolsysController/commit/86d435d91a0a5e93c444b9e98e4fc02c274a355b))

- **deps**: Bump zeroconf from 0.150.0 to 0.151.3
  ([#69](https://github.com/EHylands/QolsysController/pull/69),
  [`db32117`](https://github.com/EHylands/QolsysController/commit/db3211727bc91fb93db1edac9a48f8063c1e3897))

- **deps**: Update cryptography requirement
  ([#65](https://github.com/EHylands/QolsysController/pull/65),
  [`97c4f55`](https://github.com/EHylands/QolsysController/commit/97c4f556ba28d532cc1a7050ecc19a3183d1d2da))


## v1.7.1 (2026-08-27)

### Bug Fixes

- Validate thermostat mode values during parsing
  ([`1b67bb4`](https://github.com/EHylands/QolsysController/commit/1b67bb4d5c7fbf02200159bf9c8f9804f73eb5b5))

### Chores

- Update semantic release
  ([`4011a24`](https://github.com/EHylands/QolsysController/commit/4011a24a168a90129e6393ad460d870daedb1a23))

- **deps**: Bump thollander/actions-comment-pull-request from 2 to 3
  ([#46](https://github.com/EHylands/QolsysController/pull/46),
  [`9958c6a`](https://github.com/EHylands/QolsysController/commit/9958c6a2db1a0730fe16816ae30ede445ae0e5e2))


## v1.7.0 (2026-08-10)

### Chores

- **deps**: Bump cffi from 2.1.0 to 2.1.1
  ([#63](https://github.com/EHylands/QolsysController/pull/63),
  [`a000a74`](https://github.com/EHylands/QolsysController/commit/a000a74101592bcf1b078d6637a1f8f8815663e4))

- **deps**: Update cryptography requirement
  ([#62](https://github.com/EHylands/QolsysController/pull/62),
  [`0dec507`](https://github.com/EHylands/QolsysController/commit/0dec507114659daaf6818976041f8e116e38382b))

### Features

- Support entry delay pending status
  ([`9f2f6ae`](https://github.com/EHylands/QolsysController/commit/9f2f6ae263595290a37edcd05c13b44fb9ef9ccb))


## v1.6.7 (2026-08-10)

### Bug Fixes

- Add pairing port setting
  ([`8655fa0`](https://github.com/EHylands/QolsysController/commit/8655fa0588f6f08f8fef1750baa7b0faae49f01e))


## v1.6.6 (2026-08-08)

### Bug Fixes

- Convert exception group to single exception
  ([`47b50a4`](https://github.com/EHylands/QolsysController/commit/47b50a49b80aec9e4c327412ebf32c72653eabdb))


## v1.6.5 (2026-08-08)

### Bug Fixes

- Update exception handling
  ([`3d7da61`](https://github.com/EHylands/QolsysController/commit/3d7da61e00a923a05a4b5dd506de73e4f1da489b))


## v1.6.4 (2026-08-07)

### Bug Fixes

- Pairing server timeout raise qolsys configuration error
  ([`d23f0c4`](https://github.com/EHylands/QolsysController/commit/d23f0c42de4ef7e30e4a60911ec9ea69a69120c2))


## v1.6.3 (2026-08-07)

### Bug Fixes

- Add pairing server timeout
  ([`e6e4878`](https://github.com/EHylands/QolsysController/commit/e6e48781ac1894611549524c4c8dc6481f30aa87))

- Add pairing server timeout
  ([`a205b86`](https://github.com/EHylands/QolsysController/commit/a205b86154340fd190446dad546bdcd10851ade1))


## v1.6.2 (2026-08-07)

### Bug Fixes

- Enhance pairing process reliability
  ([`5bcd7af`](https://github.com/EHylands/QolsysController/commit/5bcd7afac30e135a15e46b3aa8f0c9ecfa3c66e1))

### Chores

- **deps**: Bump actions/setup-python from 6 to 7
  ([#61](https://github.com/EHylands/QolsysController/pull/61),
  [`0e21168`](https://github.com/EHylands/QolsysController/commit/0e211682b6c4312028b09d19e063eeedf6dd233f))

- **deps**: Bump cffi from 2.0.0 to 2.1.0
  ([#60](https://github.com/EHylands/QolsysController/pull/60),
  [`72e9970`](https://github.com/EHylands/QolsysController/commit/72e997023c62582e77971f64ee9240fb24433dc5))


## v1.6.1 (2026-08-06)

### Bug Fixes

- Prevent controller from reporting new columns in history table
  ([`0fc6567`](https://github.com/EHylands/QolsysController/commit/0fc6567ff0f73c1e8fa60aefa7d3780ffb78f2f8))


## v1.6.0 (2026-07-21)

### Features

- Introducing strict typing
  ([`96f97b1`](https://github.com/EHylands/QolsysController/commit/96f97b183eba1af7c4440361892c62fb01f8f3b1))


## v1.5.3 (2026-07-10)

### Bug Fixes

- Disable open safety zone bypass
  ([`797608d`](https://github.com/EHylands/QolsysController/commit/797608d3e243aef1e4ea4354af5ad03ea727e104))


## v1.5.2 (2026-07-05)

### Bug Fixes

- Adding completed quick exit state
  ([`90bcde1`](https://github.com/EHylands/QolsysController/commit/90bcde1048bfa363e8236caa7a7f8714f669dfec))


## v1.5.1 (2026-07-04)

### Bug Fixes

- Quick_exit_state
  ([`b274a62`](https://github.com/EHylands/QolsysController/commit/b274a629bc105edb3ce16e43900fce13796c49ff))

- Quick_exit_state
  ([`0491a3c`](https://github.com/EHylands/QolsysController/commit/0491a3cb87da51449c8fbc24d0a881a8b9619375))


## v1.5.0 (2026-07-04)

### Chores

- **deps**: Bump zeroconf from 0.149.17 to 0.150.0
  ([#57](https://github.com/EHylands/QolsysController/pull/57),
  [`50e6773`](https://github.com/EHylands/QolsysController/commit/50e6773ba44655bf5aedc5273daf1799d8ba8a9d))

### Features

- Add quick_exit() panel command ([#59](https://github.com/EHylands/QolsysController/pull/59),
  [`75760f4`](https://github.com/EHylands/QolsysController/commit/75760f46eeb1e7731e2a208f8077fc36e55fa9ad))

- Parse quick_exit_state and expose it on the partition
  ([#59](https://github.com/EHylands/QolsysController/pull/59),
  [`75760f4`](https://github.com/EHylands/QolsysController/commit/75760f46eeb1e7731e2a208f8077fc36e55fa9ad))

- Quick exit ([#59](https://github.com/EHylands/QolsysController/pull/59),
  [`75760f4`](https://github.com/EHylands/QolsysController/commit/75760f46eeb1e7731e2a208f8077fc36e55fa9ad))


## v1.4.0 (2026-07-04)

### Features

- Add quick_exit() panel command ([#58](https://github.com/EHylands/QolsysController/pull/58),
  [`33f23ad`](https://github.com/EHylands/QolsysController/commit/33f23ad44b8c5e8733da7a3681731e1ae5257ba7))

- Parse quick_exit_state and expose it on the partition
  ([#58](https://github.com/EHylands/QolsysController/pull/58),
  [`33f23ad`](https://github.com/EHylands/QolsysController/commit/33f23ad44b8c5e8733da7a3681731e1ae5257ba7))

- Quick exit ([#58](https://github.com/EHylands/QolsysController/pull/58),
  [`33f23ad`](https://github.com/EHylands/QolsysController/commit/33f23ad44b8c5e8733da7a3681731e1ae5257ba7))


## v1.3.17 (2026-07-03)

### Bug Fixes

- Adding SAFETY_SENSOR_QUICK_EXIT setting
  ([`5e7f286`](https://github.com/EHylands/QolsysController/commit/5e7f2867d594f4c1f31d58237d09bfdb0f69e4d2))

- Adding SAFETY_SENSOR_QUICK_EXIT setting
  ([`8e98c91`](https://github.com/EHylands/QolsysController/commit/8e98c91e3cb104c09a066b15d53a3f6485765a3e))


## v1.3.16 (2026-06-24)

### Bug Fixes

- Crypto
  ([`55fe28b`](https://github.com/EHylands/QolsysController/commit/55fe28b74de5eb0d5c97994140f71d93c5fe4edd))

### Chores

- Create commitlint.config.js
  ([`eb1e0f6`](https://github.com/EHylands/QolsysController/commit/eb1e0f65ff4648bffe7ce9756b19625f6eb02989))

- Disable commitlin
  ([`aedd159`](https://github.com/EHylands/QolsysController/commit/aedd1596109b8b7a7290f5c41b98a5094e784c12))

- Pdate commitlint.config.mjs
  ([`09b01f4`](https://github.com/EHylands/QolsysController/commit/09b01f4decbb174e865fc2cb67e31d4e7cf40764))

- Rename commitlint.config.js to commitlint.config.mjs
  ([`4188ff2`](https://github.com/EHylands/QolsysController/commit/4188ff2c2a377d94084ec4bfdcd7a15717b27fe8))

- Update tags.yml
  ([`4db401d`](https://github.com/EHylands/QolsysController/commit/4db401d0bb2953b54ab919a13620de2d969c83c4))

- Update tags.yml
  ([`17f2e78`](https://github.com/EHylands/QolsysController/commit/17f2e78e5bbf3799a16b72799a3382db4b5b88c4))

- Update tags.yml
  ([`57c526f`](https://github.com/EHylands/QolsysController/commit/57c526fdda8c2ae551972d0a4bdf3dcaea1004b7))

- Update tags.yml
  ([`eb436be`](https://github.com/EHylands/QolsysController/commit/eb436be24aa6686ea73c0556686d5f8f1873e383))

- **deps**: Bump actions/checkout from 6 to 7
  ([#55](https://github.com/EHylands/QolsysController/pull/55),
  [`cc25258`](https://github.com/EHylands/QolsysController/commit/cc252581262dc8bb0a8640ac882fc46ec0f59608))

- **deps**: Bump zeroconf from 0.149.16 to 0.149.17
  ([#56](https://github.com/EHylands/QolsysController/pull/56),
  [`197ea36`](https://github.com/EHylands/QolsysController/commit/197ea3658303db342616f6d11022c55c111b60e9))

- **deps**: Update cryptography requirement
  ([#54](https://github.com/EHylands/QolsysController/pull/54),
  [`ae37b9c`](https://github.com/EHylands/QolsysController/commit/ae37b9c6d36dd4c47e808f9c6614d701bd6613fa))


## v1.3.15 (2026-06-21)

### Bug Fixes

- Allow controller to parse list fan_mode
  ([`a12b2c8`](https://github.com/EHylands/QolsysController/commit/a12b2c83b372431debfb13e8a64c5bad8d8b62da))


## v1.3.14 (2026-06-14)

### Bug Fixes

- Add garageTilt1 zone sensor group
  ([`81329b6`](https://github.com/EHylands/QolsysController/commit/81329b608ee76322f19fa0dcd76112f22200b7eb))


## v1.3.13 (2026-06-08)

### Bug Fixes

- Enable auto-bypass for safety sensor when enabled on pane;
  ([`354ad5d`](https://github.com/EHylands/QolsysController/commit/354ad5d263985eded277c13621cf730e906cd3f4))


## v1.3.12 (2026-06-08)

### Bug Fixes

- Auto-bypass safety sensor if enabled on main panel
  ([`9a0c3a8`](https://github.com/EHylands/QolsysController/commit/9a0c3a848210b7b33766cb1627aac2b0689c7e8d))


## v1.3.11 (2026-06-08)

### Bug Fixes

- Use random mqtt client_id
  ([`79df97b`](https://github.com/EHylands/QolsysController/commit/79df97b55d45b88a93c6beb03442d5ed3bdb6e65))


## v1.3.10 (2026-06-08)

### Bug Fixes

- Reconnect on operation timeout error
  ([`de3a74d`](https://github.com/EHylands/QolsysController/commit/de3a74da056a80c1c012c5961ec8b2d5d3057371))


## v1.3.9 (2026-05-31)

### Bug Fixes

- Remove extra await asyncio.sleep(delay)
  ([`10dc4fa`](https://github.com/EHylands/QolsysController/commit/10dc4fa96c3dec86482d9e224c6de82282a9ade5))


## v1.3.8 (2026-05-31)

### Bug Fixes

- Remove extra await asyncio.sleep(delay)
  ([`a95151d`](https://github.com/EHylands/QolsysController/commit/a95151d656e2aa41f2d06fd86faec996e52921a4))


## v1.3.7 (2026-05-31)

### Bug Fixes

- Remove extra await asyncio.sleep(delay)
  ([`ab50fcd`](https://github.com/EHylands/QolsysController/commit/ab50fcd61c336cdf2ec0eb970c5982bc8892ef95))

### Chores

- Fix typos ([#52](https://github.com/EHylands/QolsysController/pull/52),
  [`b2aea12`](https://github.com/EHylands/QolsysController/commit/b2aea12a0d7519ebbb3c3f04f7b6cf0f5d159583))


## v1.3.6 (2026-05-31)

### Bug Fixes

- Improve asyncio lifecycle and signal handling
  ([`e356b33`](https://github.com/EHylands/QolsysController/commit/e356b33d321c2ac7601a6bc3b577d233f3d54e13))


## v1.3.5 (2026-05-31)

### Bug Fixes

- Use TaskGroup for concurrent task management
  ([`fbdc0a1`](https://github.com/EHylands/QolsysController/commit/fbdc0a188e4c7def2b62e06edae7f42fe23cae4c))


## v1.3.4 (2026-05-28)

### Bug Fixes

- Prevent cli.py from shutting down on startup
  ([`72a1820`](https://github.com/EHylands/QolsysController/commit/72a1820a0528b91ef243e21226aeae5affed0672))


## v1.3.3 (2026-05-28)

### Bug Fixes

- Prevent cli.py from shutting down on startup
  ([`58ec1ce`](https://github.com/EHylands/QolsysController/commit/58ec1ce30e99de9c75912eb70949644e64f60c30))

### Chores

- **deps**: Bump zeroconf from 0.149.4 to 0.149.16
  ([#49](https://github.com/EHylands/QolsysController/pull/49),
  [`113e0b0`](https://github.com/EHylands/QolsysController/commit/113e0b0f91db8638c35a401118637ebdee376a77))


## v1.3.2 (2026-05-27)

### Bug Fixes

- **deps**: Bump cryptography to v48.0.0
  ([`2f5dd70`](https://github.com/EHylands/QolsysController/commit/2f5dd706bbaeaf65d0db16213fcaeb9c12938be4))

### Chores

- **deps**: Update cryptography requirement
  ([#47](https://github.com/EHylands/QolsysController/pull/47),
  [`502e953`](https://github.com/EHylands/QolsysController/commit/502e95389cb15977bbdd8d48f92b3d4f6f30286e))


## v1.3.1 (2026-05-25)

### Bug Fixes

- Allow stopped to connecting state transition
  ([`838b7a9`](https://github.com/EHylands/QolsysController/commit/838b7a9a363e72f4dd1e1c61253991fc193b74d4))


## v1.3.0 (2026-05-25)

### Features

- Updated pairing_server and reconnection logic
  ([`d4f2664`](https://github.com/EHylands/QolsysController/commit/d4f26644fdc4f177829614fd5950cfdd2c0fa418))


## v1.2.1 (2026-05-23)

### Bug Fixes

- Hardening key exchange for special characters
  ([`59463dd`](https://github.com/EHylands/QolsysController/commit/59463dd6961e4784dcb1b75b6cc6a2c71f95b2c3))

### Chores

- Use personnal token
  ([`5948f8d`](https://github.com/EHylands/QolsysController/commit/5948f8dd0114ffb63604e44f55b1d443763bbe47))


## v1.2.0 (2026-05-18)

### Chores

- Publish to pypi on tag creation
  ([`fe27318`](https://github.com/EHylands/QolsysController/commit/fe27318f799d7d353fb09d1c6a85e21e1eec35a1))

- **deps**: Bump zeroconf from 0.148.0 to 0.149.4
  ([#48](https://github.com/EHylands/QolsysController/pull/48),
  [`3006907`](https://github.com/EHylands/QolsysController/commit/3006907f63b63f02f3fb9088a7436f0b55d2d7e7))

### Features

- Now allow external zeroconf instance as ha requirement
  ([`5b3a178`](https://github.com/EHylands/QolsysController/commit/5b3a1786d884572790f17ae9e985ed729a1680dc))


## v1.1.2 (2026-05-18)

### Bug Fixes

- Stop_operation on ssl error
  ([`d9e504e`](https://github.com/EHylands/QolsysController/commit/d9e504efc902723aed18c176c219ef154299a353))

### Chores

- Publish to pypi on new release
  ([`4373195`](https://github.com/EHylands/QolsysController/commit/4373195f355720632d69763e0e699e09f2a4604e))


## v1.1.1 (2026-05-18)

### Bug Fixes

- Stop reconnect loop on configuration error
  ([`e200e3c`](https://github.com/EHylands/QolsysController/commit/e200e3c4706728c45fcce25587cd2ebb1a45fe59))

- Stop reconnect loop on configuration error
  ([`53cf5bd`](https://github.com/EHylands/QolsysController/commit/53cf5bdd2dc3b7938fb4734b57c8e31fe6ac3686))

### Chores

- Publish new pypi version on new tag
  ([`d68fdc8`](https://github.com/EHylands/QolsysController/commit/d68fdc810fa1a90a03adaa13d9307b5a4acfb5f1))


## v1.1.0 (2026-05-16)

### Features

- Partion last_error
  ([`549c09e`](https://github.com/EHylands/QolsysController/commit/549c09e58739fde6ac29372652c19138a2f1baad))


## v1.0.24 (2026-05-16)

### Bug Fixes

- Mqtt publish queue and operation error management
  ([`13fff28`](https://github.com/EHylands/QolsysController/commit/13fff28b511658d03355bd100edad8af4a70a15f))

- Mqtt publish queue and operation error management
  ([`ad0860d`](https://github.com/EHylands/QolsysController/commit/ad0860d969b51360a2522e6207f5c0d7fb85f576))


## v1.0.23 (2026-05-11)

### Bug Fixes

- Cryptography>=44.0.1,<=47.0.0 requirement
  ([`04d3520`](https://github.com/EHylands/QolsysController/commit/04d352072c92371932fe17663e10120803460c66))


## v1.0.22 (2026-05-11)

### Bug Fixes

- Fix Brooker typo and reset cryptography dependency
  ([`c70c8b6`](https://github.com/EHylands/QolsysController/commit/c70c8b6cb45fa82c56c8249106b4301fc6e43a25))

### Chores

- Broker typo
  ([`00712b6`](https://github.com/EHylands/QolsysController/commit/00712b6400fe2a83e69578fce7bb0b6fc6113e50))

- Fix "brooker" typo to "broker"
  ([`c7991b1`](https://github.com/EHylands/QolsysController/commit/c7991b1e2fdfae6a482a7420426dffceccf0a5c1))

- Fix "brooker" typo to "broker"
  ([`5769d4c`](https://github.com/EHylands/QolsysController/commit/5769d4cf61b145334d6ee36d2a66ec4170559d62))

- Reset cryptography dependency to older versio
  ([`42386e5`](https://github.com/EHylands/QolsysController/commit/42386e5d5517bee30b2c2c11cbd6f91ed5b7a014))

- Update CI-CD job names
  ([`976d4f4`](https://github.com/EHylands/QolsysController/commit/976d4f4f55bcc87f542858634053292dd4b5e807))

- **deps**: Bump actions/checkout from 4 to 6
  ([#45](https://github.com/EHylands/QolsysController/pull/45),
  [`a4b9299`](https://github.com/EHylands/QolsysController/commit/a4b9299d54037c0fd6925dc23a991a24ac0f29e3))

- **deps**: Bump actions/setup-python from 5 to 6
  ([#44](https://github.com/EHylands/QolsysController/pull/44),
  [`04e5bb6`](https://github.com/EHylands/QolsysController/commit/04e5bb6c0c41b2a540557c0e21e39c038a94f4cb))

- **deps**: Bump cryptography from 47.0.0 to 48.0.0
  ([#42](https://github.com/EHylands/QolsysController/pull/42),
  [`9d9755b`](https://github.com/EHylands/QolsysController/commit/9d9755b7c5ac00c3b8e5a67e2c915921e7afb4c2))

- **deps**: Bump wagoid/commitlint-github-action from 5 to 6
  ([#43](https://github.com/EHylands/QolsysController/pull/43),
  [`f206016`](https://github.com/EHylands/QolsysController/commit/f206016d51d83b921c8c106ad3c00368ed061ee7))


## v1.0.21 (2026-05-08)

### Bug Fixes

- Resolve issue where panel failed to reconnect after stop_operation() was called
  ([`bd0169c`](https://github.com/EHylands/QolsysController/commit/bd0169c08e5f352b1b5b57ccebccf0c2e6ff1d0d))

### Chores

- Update Readme.md
  ([`7110813`](https://github.com/EHylands/QolsysController/commit/71108131750d36d1c82881c1871cb1ac72c266ea))


## v1.0.20 (2026-05-07)

### Bug Fixes

- Removing break from final statement
  ([`c03c034`](https://github.com/EHylands/QolsysController/commit/c03c034e40b1eafacd7b85e49160b75b57a4f7d3))


## v1.0.19 (2026-05-06)

### Bug Fixes

- Ci-cd last try
  ([`74eb86b`](https://github.com/EHylands/QolsysController/commit/74eb86b7c591a52938f1ec67713480d5e8501b33))


## v1.0.18 (2026-05-06)

### Bug Fixes

- Trigger CI rebuild
  ([`c34f4e1`](https://github.com/EHylands/QolsysController/commit/c34f4e141d8ee06e97573d3adea6bb3dae8d8f82))

- Trigger ci-cd
  ([`16d254c`](https://github.com/EHylands/QolsysController/commit/16d254ced6eefdbd579bf13940b990ea30f61143))


## v1.0.17 (2026-05-06)

### Bug Fixes

- Ci-cd push tags
  ([`ccab9ea`](https://github.com/EHylands/QolsysController/commit/ccab9eac37aa4bcd92a8a9d8b5e8ccadf1c6629f))


## v1.0.16 (2026-05-06)

### Bug Fixes

- Ci-cd pypi on tag
  ([`1904ec0`](https://github.com/EHylands/QolsysController/commit/1904ec042c932b5b0c14bd579d2686b695a5ce2a))


## v1.0.15 (2026-05-06)

### Bug Fixes

- Ci-cd publish
  ([`cadc771`](https://github.com/EHylands/QolsysController/commit/cadc771af75a6ebe88b2ca3da0214ba8851c08ea))


## v1.0.14 (2026-05-06)

### Bug Fixes

- Ci-cd
  ([`a493a31`](https://github.com/EHylands/QolsysController/commit/a493a3189622833bc0b18bceccc8c867e6b1dd6d))


## v1.0.13 (2026-05-06)

### Bug Fixes

- Ci-cd release on new tag
  ([`9e342a2`](https://github.com/EHylands/QolsysController/commit/9e342a2005deab36b6e41bffb04f35d798a83ca3))


## v1.0.12 (2026-05-06)

### Bug Fixes

- Ci-cd pipeline
  ([`dbfc83d`](https://github.com/EHylands/QolsysController/commit/dbfc83deac253a62a3d4d6750a040214cb1d41d8))


## v1.0.11 (2026-05-06)

### Bug Fixes

- Ci-cd
  ([`39613be`](https://github.com/EHylands/QolsysController/commit/39613be208cfa7fe9ce0bdc4ab498ed6940a90dd))


## v1.0.10 (2026-05-06)

### Bug Fixes

- Ci-cd 3 pipeline
  ([`9d8dac0`](https://github.com/EHylands/QolsysController/commit/9d8dac0c3afb414e3100e775476ed9aae864be19))

### Chores

- Save local changes
  ([`74784ad`](https://github.com/EHylands/QolsysController/commit/74784adb0fa7249a583f332915ed51074c5a3cf4))


## v1.0.9 (2026-05-06)

### Bug Fixes

- Ci-cd
  ([`53c3b6c`](https://github.com/EHylands/QolsysController/commit/53c3b6c0ad0f035678962cc238b1d7b902228c56))


## v1.0.8 (2026-05-06)

### Bug Fixes

- Ci-cd (separate in 2 files)
  ([`c8f3250`](https://github.com/EHylands/QolsysController/commit/c8f32501516e4714e09d4be290168c1f3bdd079a))


## v1.0.7 (2026-05-06)

### Bug Fixes

- (ci-cd) publish.yml
  ([`f061a52`](https://github.com/EHylands/QolsysController/commit/f061a52f005a26373e22e73ca6cb9e2ba6ef475f))

- Ci-cd
  ([`a5d4cb8`](https://github.com/EHylands/QolsysController/commit/a5d4cb802ba2a3ffffa87de904255c24d6d455bc))


## v1.0.4 (2026-05-05)

### Bug Fixes

- Ci-cd
  ([`a40a417`](https://github.com/EHylands/QolsysController/commit/a40a417b5b9c07039c7810da20333104a0fa3221))

- Ci-cd
  ([`4bafdff`](https://github.com/EHylands/QolsysController/commit/4bafdff12c5612a1e8f62f4dbd8f4d2fa0ead059))

- Zone sensor group takeovermodule and nightmotion
  ([#38](https://github.com/EHylands/QolsysController/pull/38),
  [`25e6784`](https://github.com/EHylands/QolsysController/commit/25e6784af955f90dc269d145dd0340de62d94435))

### Chores

- Ci-cd
  ([`3d7f2ad`](https://github.com/EHylands/QolsysController/commit/3d7f2ad9b59ad5a6999057ddca84bd3726f9d384))


## v1.0.3 (2026-05-05)


## v1.0.2 (2026-05-05)

### Bug Fixes

- Ci-cd pipeline
  ([`a3cd266`](https://github.com/EHylands/QolsysController/commit/a3cd26611747d5bca2bc561d3828c6683c30285e))


## v1.0.1 (2026-05-04)

### Bug Fixes

- Ci-cd pipeline
  ([`50c322f`](https://github.com/EHylands/QolsysController/commit/50c322f7286ff65f66dd079b5a1d78e6c27bc014))

- Trigger 1.0.1 release
  ([`8a27882`](https://github.com/EHylands/QolsysController/commit/8a278825f898315a04517a97218e8d4a97813930))

- Trigger next release
  ([`1559963`](https://github.com/EHylands/QolsysController/commit/1559963dc197c41271f7df6dab4a968f7c334ecf))


## v1.0.0 (2026-05-04)


## v0.5.8 (2026-05-02)


## v0.5.7 (2026-04-27)


## v0.5.6 (2026-04-20)


## v0.5.5 (2026-04-13)


## v0.5.4 (2026-04-13)


## v0.5.3 (2026-04-13)


## v0.5.2 (2026-04-12)


## v0.5.1 (2026-04-12)


## v0.5.0 (2026-04-12)


## v0.4.37 (2026-03-28)


## v0.4.36 (2026-03-27)


## v0.4.35 (2026-03-27)


## v0.4.34 (2026-03-24)


## v0.4.33 (2026-03-22)


## v0.4.32 (2026-03-22)


## v0.4.31 (2026-03-22)


## v0.4.30 (2026-03-20)


## v0.4.29 (2026-03-20)


## v0.4.28 (2026-03-10)


## v0.4.27 (2026-03-08)


## v0.4.26 (2026-03-07)


## v0.4.25 (2026-03-07)


## v0.4.24 (2026-03-07)


## v0.4.23 (2026-03-07)


## v0.4.22 (2026-03-07)


## v0.4.21 (2026-03-06)


## v0.4.20 (2026-03-04)


## v0.4.19 (2026-03-02)


## v0.4.18 (2026-02-28)


## v0.4.17 (2026-02-25)


## v0.4.16 (2026-02-24)


## v0.4.15 (2026-02-24)


## v0.4.14 (2026-02-23)


## v0.4.13 (2026-02-23)


## v0.4.12 (2026-02-23)


## v0.4.11 (2026-02-23)


## v0.4.10 (2026-02-22)


## v0.4.9 (2026-02-20)


## v0.4.8 (2026-02-20)


## v0.4.7 (2026-02-19)


## v0.4.6 (2026-02-15)


## v0.4.5 (2026-02-14)


## v0.4.4 (2026-02-05)


## v0.4.3 (2026-02-03)


## v0.4.2 (2026-02-02)


## v0.4.1 (2026-02-02)


## v0.4.0 (2026-02-02)


## v0.3.12 (2026-02-01)


## v0.3.11 (2026-01-28)


## v0.3.10 (2026-01-25)


## v0.3.9 (2026-01-25)


## v0.3.8 (2026-01-24)


## v0.3.7 (2026-01-24)


## v0.3.6 (2026-01-19)


## v0.3.4 (2026-01-18)


## v0.3.3 (2026-01-18)


## v0.3.2 (2026-01-18)


## v0.3.1 (2026-01-17)


## v0.3.0 (2026-01-17)


## v0.3.5 (2026-01-17)


## v0.2.9 (2026-01-15)


## v0.2.7 (2026-01-14)


## v0.2.5 (2026-01-11)


## v0.2.4 (2026-01-11)


## v0.2.3 (2026-01-10)


## v0.2.2 (2026-01-09)


## v0.2.0 (2026-01-09)


## v0.2.6 (2026-01-11)


## v0.1.1 (2026-01-08)


## v0.1.0 (2026-01-08)


## v0.0.90 (2026-01-05)


## v0.0.89 (2026-01-05)


## v0.0.88 (2026-01-05)


## v0.0.87 (2026-01-04)


## v0.0.86 (2026-01-03)


## v0.0.85 (2026-01-02)


## v0.0.84 (2026-01-02)


## v0.0.83 (2026-01-02)


## v0.0.82 (2026-01-02)


## v0.0.81 (2026-01-01)


## v0.0.80 (2026-01-01)


## v0.0.79 (2025-12-30)


## v0.0.78 (2025-12-30)


## v0.0.77 (2025-12-28)


## v0.0.76 (2025-12-26)


## v0.0.75 (2025-12-25)


## v0.0.74 (2025-12-24)


## v0.0.73 (2025-12-24)


## v0.0.72 (2025-12-23)


## v0.0.71 (2025-12-23)


## v0.0.70 (2025-12-21)


## v0.0.69 (2025-12-21)


## v0.0.68 (2025-12-21)


## v0.0.67 (2025-12-13)


## v0.0.66 (2025-12-13)


## v0.0.65 (2025-12-10)


## v0.0.64 (2025-12-09)


## v0.0.63 (2025-12-08)


## v0.0.62 (2025-12-05)


## v0.0.61 (2025-12-05)


## v0.0.60 (2025-11-20)


## v0.0.59 (2025-11-20)


## v0.0.58 (2025-11-19)


## v0.0.57 (2025-11-19)


## v0.0.56 (2025-11-12)


## v0.0.55 (2025-11-12)


## v0.0.54 (2025-11-11)


## v0.0.53 (2025-11-10)


## v0.0.52 (2025-11-09)


## v0.0.51 (2025-11-09)


## v0.0.50 (2025-11-08)


## v0.0.49 (2025-11-08)


## v0.0.48 (2025-11-04)


## v0.0.47 (2025-10-28)


## v0.0.46 (2025-10-28)


## v0.0.45 (2025-10-28)


## v0.0.44 (2025-10-27)


## v0.0.43 (2025-10-27)


## v0.0.42 (2025-10-27)


## v0.0.41 (2025-10-27)


## v0.0.40 (2025-10-21)


## v0.0.39 (2025-10-21)


## v0.0.38 (2025-10-21)


## v0.0.37 (2025-10-20)


## v0.0.36 (2025-10-19)


## v0.0.35 (2025-10-19)


## v0.0.34 (2025-10-15)


## v0.0.33 (2025-10-15)


## v0.0.32 (2025-10-15)


## v0.0.31 (2025-10-13)


## v0.0.30 (2025-10-13)


## v0.0.29 (2025-10-13)


## v0.0.27 (2025-10-13)


## v0.0.26 (2025-10-13)


## v0.0.25 (2025-10-13)


## v0.0.24 (2025-10-12)


## v0.0.23 (2025-10-12)


## v0.0.22 (2025-10-12)


## v0.0.21 (2025-10-12)


## v0.0.20 (2025-10-12)


## v0.0.19 (2025-10-11)


## v0.0.18 (2025-10-10)


## v0.0.17 (2025-10-10)


## v0.0.16 (2025-10-08)


## v0.0.15 (2025-10-08)


## v0.0.14 (2025-10-08)


## v0.0.13 (2025-10-08)


## v0.0.12 (2025-10-08)


## v0.0.10 (2025-10-08)


## v0.0.9 (2025-10-05)


## v0.0.8 (2025-09-29)


## v0.0.7 (2025-09-29)


## v0.0.6 (2025-09-29)


## v0.0.5 (2025-09-28)


## v0.0.4 (2025-09-28)


## v0.0.3 (2025-09-28)

- Initial Release
