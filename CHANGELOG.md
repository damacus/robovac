# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.7.0](https://github.com/damacus/robovac/compare/v2.6.1...v2.7.0) (2026-12-29)


### Features

* add Arabic translation ([#683](https://github.com/damacus/robovac/issues/683)) ([fffb0b1](https://github.com/damacus/robovac/commit/fffb0b194af12722933358c2a4d4f0bbbe85b022))
* **T2259:** expose fan speed select and cleaning stats for G32 Pro ([#699](https://github.com/damacus/robovac/issues/699)) ([3e25a40](https://github.com/damacus/robovac/commit/3e25a404958b777ba4b94ccf73d993009377b4ee))


### Bug Fixes

* **ci:** use Home Assistant's Bluetooth test dependencies ([#694](https://github.com/damacus/robovac/issues/694)) ([ae3cee3](https://github.com/damacus/robovac/commit/ae3cee336b04611c081c312c594c6ef3700c2858))
* don't fail disconnect when closing raises the reset again ([#680](https://github.com/damacus/robovac/issues/680)) ([34cfb10](https://github.com/damacus/robovac/commit/34cfb10827592b2d208e57bb51d09bbc15db8c62))
* gate Renovate automerge on age and CI ([915f10e](https://github.com/damacus/robovac/commit/915f10e06eda2eac52ae9449c5a44ad9c8e7b656))
* inherit the full non-major policy from the central Renovate config ([#695](https://github.com/damacus/robovac/issues/695)) ([75aea2f](https://github.com/damacus/robovac/commit/75aea2f44e7f5c430a4b799683f3e5d761fd38bf))
* **T2118:** report standby/returning states and send lowercase auto mode ([#672](https://github.com/damacus/robovac/issues/672)) ([3c2a995](https://github.com/damacus/robovac/commit/3c2a9954cd2922d07b5c659bb72d238f338c95f8))


### Documentation

* rework the README and link the documentation pages ([#698](https://github.com/damacus/robovac/issues/698)) ([c16da4f](https://github.com/damacus/robovac/commit/c16da4f730d8d351b29bea4225bed0bc82c9f287))

## [2.6.1](https://github.com/damacus/robovac/compare/v2.6.0...v2.6.1) (2026-12-07)


### Bug Fixes

* correct S1 Pro work status and error mapping ([#663](https://github.com/damacus/robovac/issues/663)) ([7fde9bd](https://github.com/damacus/robovac/commit/7fde9bd836484c82052883fa5c2ca83d3dab8a2f))
* **T2194:** map RETURN_HOME to boolean True ([#667](https://github.com/damacus/robovac/issues/667)) ([08574df](https://github.com/damacus/robovac/commit/08574df188174a772d83aa7f780c8c3f968dbaa9))

## [2.6.0](https://github.com/damacus/robovac/compare/v2.5.2...v2.6.0) (2026-11-23)


### Features

* **T2276:** add map camera for X8-Pro-class devices ([#636](https://github.com/damacus/robovac/issues/636)) ([fa8a4b5](https://github.com/damacus/robovac/commit/fa8a4b5c2b5e0ae80bfc6ee4029e653253fd1ba2))
* **T2276:** expose native DPS entities for X8 Pro SES ([#621](https://github.com/damacus/robovac/issues/621)) ([14e2a70](https://github.com/damacus/robovac/commit/14e2a702b1f34217bc56ba1cd7a3ececc14f4935))


### Bug Fixes

* **ci:** use the installed HA test harness ([#661](https://github.com/damacus/robovac/issues/661)) ([126a71c](https://github.com/damacus/robovac/commit/126a71c86a4c75011c7096496ea78d1bf74b1391))
* read L60 battery from DPS 161 when 163 is absent ([#640](https://github.com/damacus/robovac/issues/640)) ([fc99a07](https://github.com/damacus/robovac/commit/fc99a071b1a64bd45a01fb76cb9800b747e9064b))
* **sensor:** migrate legacy battery unique_id to post-[#21](https://github.com/damacus/robovac/issues/21) scheme ([#623](https://github.com/damacus/robovac/issues/623)) ([52bf690](https://github.com/damacus/robovac/commit/52bf690a354dd4e54a0ca585b0ad8b23083ee269))
* **T2258:** show return to dock on the G20 Hybrid ([#648](https://github.com/damacus/robovac/issues/648)) ([47e9549](https://github.com/damacus/robovac/commit/47e95493e73b378663aae95efe1e834f0b71a6ab))

## [2.5.2](https://github.com/damacus/robovac/compare/v2.5.1...v2.5.2) (2026-11-06)


### Bug Fixes

* route return-home mappings ([#578](https://github.com/damacus/robovac/issues/578)) ([3be3e53](https://github.com/damacus/robovac/commit/3be3e53cfb8779d1e832a2bee94c383236b3f63c))

## [2.5.1](https://github.com/damacus/robovac/compare/v2.5.0...v2.5.1) (2026-11-06)


### Bug Fixes

* avoid duplicate reload and invalid discovery IP updates ([#642](https://github.com/damacus/robovac/issues/642)) ([0cc9809](https://github.com/damacus/robovac/commit/0cc98096a7d8d158dbfde603c76e11fd0623e680))
* map translated X8 and LR30 vacuum status ([#643](https://github.com/damacus/robovac/issues/643)) ([57fa849](https://github.com/damacus/robovac/commit/57fa8490045483021a30ce372e6cab2d86e3657f))
* preserve config entry data when setting static IP ([#641](https://github.com/damacus/robovac/issues/641)) ([b2c385f](https://github.com/damacus/robovac/commit/b2c385fc8aa885292a02cab8549da9e104e2150e))
* return T2181 vacuum to dock ([#650](https://github.com/damacus/robovac/issues/650)) ([9be90a4](https://github.com/damacus/robovac/commit/9be90a437575ba2e397106c273226e01bc0d7761))
* **T2193:** avoid auto clean trigger after room selection ([#644](https://github.com/damacus/robovac/issues/644)) ([4df236c](https://github.com/damacus/robovac/commit/4df236c42959a6ec197a3d7408d577830d43c0cc))
* **T2267:** preserve connection failure sentinel ([#645](https://github.com/damacus/robovac/issues/645)) ([0cf8e1a](https://github.com/damacus/robovac/commit/0cf8e1a53f8c4031487f69234839819deb916d94))

## [2.5.0](https://github.com/damacus/robovac/compare/v2.4.3...v2.5.0) (2026-09-30)


### Features

* add error code 7032 mapping for T2277/T2267 ([#560](https://github.com/damacus/robovac/issues/560)) ([6237872](https://github.com/damacus/robovac/commit/62378728890ee3d0f3665a498b0a35fd33e65e42))
* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* expose T2252 consumables ([#596](https://github.com/damacus/robovac/issues/596)) ([d2be89e](https://github.com/damacus/robovac/commit/d2be89e4aca651e1bd61abe75d086a9c8933cee7))
* **G20:** add support for RoboVac G20 (T2257) ([#612](https://github.com/damacus/robovac/issues/612)) ([a981c26](https://github.com/damacus/robovac/commit/a981c261c98e238e4d83a4ecc0103147fd7a2cf0))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2266:** Add X8 Pro ([#561](https://github.com/damacus/robovac/issues/561)) ([061fd0a](https://github.com/damacus/robovac/commit/061fd0ac7c5cbc298e2495d3eb6f524850984eae))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* advertise supported G10 Hybrid fan speeds ([398bb42](https://github.com/damacus/robovac/commit/398bb42347f90a21baaf18203470be4df2a4e6c4))
* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* report base-station maintenance as docked, not cleaning ([#615](https://github.com/damacus/robovac/issues/615)) ([c2f371f](https://github.com/damacus/robovac/commit/c2f371f9ce5a7dc4bf830c2085de22bbc8d8f9b9))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send boolean return-home command for T2190 and T2259 ([#593](https://github.com/damacus/robovac/issues/593)) ([44ac0c0](https://github.com/damacus/robovac/commit/44ac0c019543fcb7c75cf4f4db2c80bafb3040a8))
* send boolean return-home command for T2193 ([c72b094](https://github.com/damacus/robovac/commit/c72b09434e81bfd7121626260781564abef877b6))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop forcing release version 2.4.3 ([#620](https://github.com/damacus/robovac/issues/620)) ([b47c429](https://github.com/damacus/robovac/commit/b47c429c88946e54faa305b033196afbb76f3b40))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))
* **T2193:** correct LR30 Hybrid fan speed DPS ([#616](https://github.com/damacus/robovac/issues/616)) ([a0bf27f](https://github.com/damacus/robovac/commit/a0bf27f028f568fba7e4d7acf4fd4dcc012922d2))
* **T2258:** read status from DPS 2, not the stuck DPS 15 ([#598](https://github.com/damacus/robovac/issues/598)) ([63d67e6](https://github.com/damacus/robovac/commit/63d67e60de0d60f52eb5e5544954056bb189633e))
* **T2266:** enable protocol 3.5 network behaviours ([#590](https://github.com/damacus/robovac/issues/590)) ([bf858ba](https://github.com/damacus/robovac/commit/bf858badb7cc9b9fb43c0de54d6d8d70619e5095))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-08-21)


### Features

* add error code 7032 mapping for T2277/T2267 ([#560](https://github.com/damacus/robovac/issues/560)) ([6237872](https://github.com/damacus/robovac/commit/62378728890ee3d0f3665a498b0a35fd33e65e42))
* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* expose T2252 consumables ([#596](https://github.com/damacus/robovac/issues/596)) ([d2be89e](https://github.com/damacus/robovac/commit/d2be89e4aca651e1bd61abe75d086a9c8933cee7))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2266:** Add X8 Pro ([#561](https://github.com/damacus/robovac/issues/561)) ([061fd0a](https://github.com/damacus/robovac/commit/061fd0ac7c5cbc298e2495d3eb6f524850984eae))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* advertise supported G10 Hybrid fan speeds ([398bb42](https://github.com/damacus/robovac/commit/398bb42347f90a21baaf18203470be4df2a4e6c4))
* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send boolean return-home command for T2190 and T2259 ([#593](https://github.com/damacus/robovac/issues/593)) ([44ac0c0](https://github.com/damacus/robovac/commit/44ac0c019543fcb7c75cf4f4db2c80bafb3040a8))
* send boolean return-home command for T2193 ([c72b094](https://github.com/damacus/robovac/commit/c72b09434e81bfd7121626260781564abef877b6))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))
* **T2258:** read status from DPS 2, not the stuck DPS 15 ([#598](https://github.com/damacus/robovac/issues/598)) ([63d67e6](https://github.com/damacus/robovac/commit/63d67e60de0d60f52eb5e5544954056bb189633e))
* **T2266:** enable protocol 3.5 network behaviours ([#590](https://github.com/damacus/robovac/issues/590)) ([bf858ba](https://github.com/damacus/robovac/commit/bf858badb7cc9b9fb43c0de54d6d8d70619e5095))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-08-19)


### Features

* add error code 7032 mapping for T2277/T2267 ([#560](https://github.com/damacus/robovac/issues/560)) ([6237872](https://github.com/damacus/robovac/commit/62378728890ee3d0f3665a498b0a35fd33e65e42))
* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* expose T2252 consumables ([#596](https://github.com/damacus/robovac/issues/596)) ([d2be89e](https://github.com/damacus/robovac/commit/d2be89e4aca651e1bd61abe75d086a9c8933cee7))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2266:** Add X8 Pro ([#561](https://github.com/damacus/robovac/issues/561)) ([061fd0a](https://github.com/damacus/robovac/commit/061fd0ac7c5cbc298e2495d3eb6f524850984eae))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* advertise supported G10 Hybrid fan speeds ([398bb42](https://github.com/damacus/robovac/commit/398bb42347f90a21baaf18203470be4df2a4e6c4))
* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send boolean return-home command for T2190 and T2259 ([#593](https://github.com/damacus/robovac/issues/593)) ([44ac0c0](https://github.com/damacus/robovac/commit/44ac0c019543fcb7c75cf4f4db2c80bafb3040a8))
* send boolean return-home command for T2193 ([c72b094](https://github.com/damacus/robovac/commit/c72b09434e81bfd7121626260781564abef877b6))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))
* **T2258:** read status from DPS 2, not the stuck DPS 15 ([#598](https://github.com/damacus/robovac/issues/598)) ([63d67e6](https://github.com/damacus/robovac/commit/63d67e60de0d60f52eb5e5544954056bb189633e))
* **T2266:** enable protocol 3.5 network behaviours ([#590](https://github.com/damacus/robovac/issues/590)) ([bf858ba](https://github.com/damacus/robovac/commit/bf858badb7cc9b9fb43c0de54d6d8d70619e5095))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-07-28)


### Features

* add error code 7032 mapping for T2277/T2267 ([#560](https://github.com/damacus/robovac/issues/560)) ([6237872](https://github.com/damacus/robovac/commit/62378728890ee3d0f3665a498b0a35fd33e65e42))
* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2266:** Add X8 Pro ([#561](https://github.com/damacus/robovac/issues/561)) ([061fd0a](https://github.com/damacus/robovac/commit/061fd0ac7c5cbc298e2495d3eb6f524850984eae))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-07-28)


### Features

* add error code 7032 mapping for T2277/T2267 ([#560](https://github.com/damacus/robovac/issues/560)) ([6237872](https://github.com/damacus/robovac/commit/62378728890ee3d0f3665a498b0a35fd33e65e42))
* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-07-14)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* isolate S1 Pro command mapping ([#530](https://github.com/damacus/robovac/issues/530)) ([779e616](https://github.com/damacus/robovac/commit/779e616fbe83f73f150d60f5564ec8ecbf2ecdd2))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-07-14)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))
* **T2267:** add error handling and activity mapping ([#539](https://github.com/damacus/robovac/issues/539)) ([5d8a84d](https://github.com/damacus/robovac/commit/5d8a84d6776219eccbd22df252324da75596c727))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore Apache-2.0 license text ([#564](https://github.com/damacus/robovac/issues/564)) ([6422cfc](https://github.com/damacus/robovac/commit/6422cfc22a3391995cf57ae6eb89cdc8ecd7fc1d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))
* stop vacuum without returning to base ([#538](https://github.com/damacus/robovac/issues/538)) ([6e74763](https://github.com/damacus/robovac/commit/6e74763989172f41c159c337cd1f78c820552554))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-06-27)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2256:** add RoboVac G40 Hybrid support ([#547](https://github.com/damacus/robovac/issues/547)) ([d869a59](https://github.com/damacus/robovac/commit/d869a5999f33365fc12af33aec8cc2a54051fed6))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* defined consumables for T2267 ([#543](https://github.com/damacus/robovac/issues/543)) ([8588273](https://github.com/damacus/robovac/commit/8588273a54395e3dd8312008c6bb06defa59bfa8))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-06-17)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))
* **T2258:** add documented T2258 support ([#522](https://github.com/damacus/robovac/issues/522)) ([bbf4ff9](https://github.com/damacus/robovac/commit/bbf4ff9da0006b4f6fafd6bec6b85ce339af4623))


### Bug Fixes

* correct L35 fan speeds ([#528](https://github.com/damacus/robovac/issues/528)) ([e5a8c93](https://github.com/damacus/robovac/commit/e5a8c931ce0fefd313d52cf0404734abd9ec66da))
* keep C10 discovery on Tuya denial ([#536](https://github.com/damacus/robovac/issues/536)) ([2da889d](https://github.com/damacus/robovac/commit/2da889dd552777034851f3d5b6e25f87135bdc22))
* preserve L60 SES custom starts ([#532](https://github.com/damacus/robovac/issues/532)) ([9b73636](https://github.com/damacus/robovac/commit/9b73636b78e6497421ee5aa61aa2b04f185ef42f))
* record connection failures by DPS ([#527](https://github.com/damacus/robovac/issues/527)) ([25e25c1](https://github.com/damacus/robovac/commit/25e25c11b9da5f4a0a7aab55a9d82bf5fd54f3cf))
* reject empty robovac setup ([#531](https://github.com/damacus/robovac/issues/531)) ([e964413](https://github.com/damacus/robovac/commit/e964413b8b9601ff52dff1ee90b7aff5c077792d))
* restore protocol 3.5 DPS fetch ([#535](https://github.com/damacus/robovac/issues/535)) ([ea96527](https://github.com/damacus/robovac/commit/ea96527e26448113e10c5ecacb4b12582f573271))
* send lowercase auto for L35 ([#534](https://github.com/damacus/robovac/issues/534)) ([a166c46](https://github.com/damacus/robovac/commit/a166c464b07c15bc57e9afb23875993a0f38626b))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-06-17)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3...v2.4.3) (2026-06-17)


### Features

* Add native Home Assistant clean segment support ([#456](https://github.com/damacus/robovac/issues/456)) ([3d20011](https://github.com/damacus/robovac/commit/3d2001158291a0a72c73ed3674d624a4947a0836))

## [2.4.3](https://github.com/damacus/robovac/compare/v2.4.3-beta.1...v2.4.3) (2026-06-17)


### Features

* add T2320 room discovery from metadata DPS ([eb5a1ec](https://github.com/damacus/robovac/commit/eb5a1ec758c5510655c76037c514533c4f316083))


### Bug Fixes

* avoid START_PAUSE overwriting return/start on shared DPS models ([#486](https://github.com/damacus/robovac/issues/486)) ([5a8aec9](https://github.com/damacus/robovac/commit/5a8aec91cc0c9a2594daba817811a5ba40c91cc9))
* remove dependency pins conflicting with homeassistant ([#500](https://github.com/damacus/robovac/issues/500)) ([36280af](https://github.com/damacus/robovac/commit/36280afcd844c24e1c90a9b77d1cd3329e73e93e))
* restore legacy robovac commands ([#515](https://github.com/damacus/robovac/issues/515)) ([d0f1013](https://github.com/damacus/robovac/commit/d0f10139ccf4f681f23dcf4a6d8bebed7637197b))
* show detailed vacuum errors ([#516](https://github.com/damacus/robovac/issues/516)) ([51ade65](https://github.com/damacus/robovac/commit/51ade652b9db07bf11fc2860efd68140799b7206))

## [2.4.3-beta.1](https://github.com/damacus/robovac/compare/v2.4.2-beta.1...v2.4.3-beta.1) (2026-05-30)


### Bug Fixes

* **T2320:** add X9 Pro mop controls and state decoding ([#467](https://github.com/damacus/robovac/issues/467)) ([413701e](https://github.com/damacus/robovac/commit/413701e4f15e4855aa97badfde66d1d2654bc07b))

## [2.4.2-beta.1](https://github.com/damacus/robovac/compare/v2.4.1-beta.1...v2.4.2-beta.1) (2026-05-30)


### Bug Fixes

* **ci:** Install Chome for LinkSpector ([3c3b1b3](https://github.com/damacus/robovac/commit/3c3b1b3bb21444b1d82911c6fad65f91d4eee35f))
* preserve original bytes for binary v3.5 payloads ([#477](https://github.com/damacus/robovac/issues/477)) ([ec5586a](https://github.com/damacus/robovac/commit/ec5586a8b9ffd85d73ca8d46dd4426637c88a163))


### Documentation

* correct T2320 supported model entry ([#485](https://github.com/damacus/robovac/issues/485)) ([2a32be2](https://github.com/damacus/robovac/commit/2a32be283c8bcdfc869375dc77099cc4f69f7c28))

## [2.4.1-beta.1](https://github.com/damacus/robovac/compare/v2.4.0-beta.1...v2.4.1-beta.1) (2026-05-17)


### Documentation

* update configuration page to reflect actual setup flow ([#422](https://github.com/damacus/robovac/issues/422)) ([4718612](https://github.com/damacus/robovac/commit/47186121af05187a81d1ed084876d38f738220bd))

## [2.4.0-beta.1](https://github.com/damacus/robovac/compare/v2.3.0-beta.1...v2.4.0-beta.1) (2026-05-05)


### Features

* **L60 SES:** Move from hard coded DPS mapping to protobuf decoding ([#432](https://github.com/damacus/robovac/issues/432)) ([7ccb545](https://github.com/damacus/robovac/commit/7ccb5455673e02c629cb5634e01ecafd6091afd5))

## [2.3.0-beta.1](https://github.com/damacus/robovac/compare/v2.2.1-beta.1...v2.3.0-beta.1) (2026-03-24)


### Features

* Optimize token generation ([#389](https://github.com/damacus/robovac/issues/389)) ([327140c](https://github.com/damacus/robovac/commit/327140c796cffb178cd801e6fbc00d9628a1ad79))

## [2.2.1-beta.1](https://github.com/damacus/robovac/compare/v2.2.0-beta.1...v2.2.1-beta.1) (2026-03-03)


### Bug Fixes

* **sensor:** properly resolve model-specific battery dps code ([#362](https://github.com/damacus/robovac/issues/362)) ([3ede55c](https://github.com/damacus/robovac/commit/3ede55cb1035c4eef94168e3a3297a349828b8c5))
* some models stuck on status "cleaning" when docked and fully charged ([#351](https://github.com/damacus/robovac/issues/351)) ([c2f4cd4](https://github.com/damacus/robovac/commit/c2f4cd4bf1db9ffc8d63a645a849ddbdaa8ff26c))

## [2.2.0-beta.1](https://github.com/damacus/robovac/compare/v2.1.0-beta.1...v2.2.0-beta.1) (2026-02-17)


### Features

* **T2276:** Add Eufy T2276 (X8 Pro SES) model support ([#341](https://github.com/damacus/robovac/issues/341)) ([eaa7040](https://github.com/damacus/robovac/commit/eaa7040c6eb6d9fc4c88321d0d8e4655e25f7d7b))

## [2.1.0-beta.1](https://github.com/damacus/robovac/compare/v2.0.1-beta.1...v2.1.0-beta.1) (2026-02-11)


### Features

* **vaccum:** add support for Eufy X10 PRO (alias T2351) ([#281](https://github.com/damacus/robovac/issues/281)) ([bc9ecaf](https://github.com/damacus/robovac/commit/bc9ecaf162b4a3db6b26f47b3d9c62ce254e2a07))


### Bug Fixes

* add boolean START_PAUSE support and status mappings for 10 vacuum models ([#338](https://github.com/damacus/robovac/issues/338)) ([8ffef5e](https://github.com/damacus/robovac/commit/8ffef5e65f80c98d0da6fd4b9ce4cf79d4593a14))
* resolve issue [#300](https://github.com/damacus/robovac/issues/300) - X8 'Pure' fan speed not setting ([#315](https://github.com/damacus/robovac/issues/315)) ([b931726](https://github.com/damacus/robovac/commit/b93172628b40931c5dd2e7797a878707df5bce0c))

## [2.0.1-beta.1](https://github.com/damacus/robovac/compare/v2.0.0-beta.1...v2.0.1-beta.1) (2026-01-06)


### Documentation

* Update supported list of robovacs ([#292](https://github.com/damacus/robovac/issues/292)) ([f1a1652](https://github.com/damacus/robovac/commit/f1a1652cefa25c6dd548f4c8f8aec35a99a4ae30))

## [2.0.0-beta.1](https://github.com/damacus/robovac/compare/v1.5.0...v2.0.0-beta.1) (2026-01-06)


### Features

* Add docs site ([#287](https://github.com/damacus/robovac/issues/287)) ([6f4560b](https://github.com/damacus/robovac/commit/6f4560b5818b7c31ccc7e9507187b3aebfb3322f))
* Add Protocol 3.4 HMAC-SHA256 support and improve decryption error handling ([#286](https://github.com/damacus/robovac/issues/286)) ([8d0eb8d](https://github.com/damacus/robovac/commit/8d0eb8d7e684db7a877a428352d36970a5569ba2))
* add protocol version selection for Tuya devices ([#278](https://github.com/damacus/robovac/issues/278)) ([7b99613](https://github.com/damacus/robovac/commit/7b99613643837dd06056a4178992538174a0621f))
* Simplify README and point to docs site ([#291](https://github.com/damacus/robovac/issues/291)) ([5e82fe8](https://github.com/damacus/robovac/commit/5e82fe8fe06e05f27c53e0ba181e18a07a301e77))


### Bug Fixes

* correct markdown table formatting in archive docs ([c79507a](https://github.com/damacus/robovac/commit/c79507a170f73f7320f824005ab7a7cb2c5201ea))


### Documentation

* Document T2276 communication issues and investigation ([#238](https://github.com/damacus/robovac/issues/238)) ([933ed71](https://github.com/damacus/robovac/commit/933ed710eb6e0d1583acd873dfd4cb4a48c450a4)), closes [#42](https://github.com/damacus/robovac/issues/42)

## [1.5.0](https://github.com/damacus/robovac/compare/v1.4.0...v1.5.0) (2025-10-22)


### Features

* **T2080:** add MOP_LEVEL command support for Eufy Clean S1 ([#236](https://github.com/damacus/robovac/issues/236)) ([a11198c](https://github.com/damacus/robovac/commit/a11198cfeb2424ee2bccb554360fea2689910629))


### Bug Fixes

* **2280:** Add stub for 2280 vacuum cleaner ([#234](https://github.com/damacus/robovac/issues/234)) ([a173e16](https://github.com/damacus/robovac/commit/a173e1671e995ecbcf6c276f315c797c6aa02e66))

## [1.4.0](https://github.com/damacus/robovac/compare/v1.3.4...v1.4.0) (2025-10-22)


### Features

* add case-insensitive value lookup utility ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))
* add command mapping tests for seven vacuum models ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))
* **battery:** Fix battery deprecation notice ([#231](https://github.com/damacus/robovac/issues/231)) ([4efd321](https://github.com/damacus/robovac/commit/4efd321a9179a886f1dd31b1cd07ebc248e5164e))
* standardise vacuum model command mappings ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))


### Bug Fixes

* **codes:** Stop duplicating codes in config ([#222](https://github.com/damacus/robovac/issues/222)) ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))
* improve logging strategy for value lookups ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))
* **python:** Drop down to python 3.13.1 to match home assistant ([#232](https://github.com/damacus/robovac/issues/232)) ([1321d46](https://github.com/damacus/robovac/commit/1321d46e7b0a760a0720fdff822825061feff395))


### Documentation

* add development guide and update README ([ff93578](https://github.com/damacus/robovac/commit/ff935781b87d55b47673b6679b49596d2f33b379))

## [1.3.4](https://github.com/damacus/robovac/compare/v1.3.3...v1.3.4) (2025-10-13)


### Documentation

* add GitHub labels system documentation ([68e1cbe](https://github.com/damacus/robovac/commit/68e1cbe33b73e9f50788a07a2c2aa9e05400f05a))

## [1.3.3](https://github.com/damacus/robovac/compare/v1.3.2...v1.3.3) (2025-10-13)


### Bug Fixes

* L60 commands ([#197](https://github.com/damacus/robovac/issues/197)) ([2fd0e9a](https://github.com/damacus/robovac/commit/2fd0e9a935100de0cba03ca6f62b0d412318e3a0))
* **logs:** Limit logging ([#215](https://github.com/damacus/robovac/issues/215)) ([9936867](https://github.com/damacus/robovac/commit/9936867910097d06d5d5bc718e6835cc3c54672c))
* **T2080:** Mapping more statuses for T2080 ([#208](https://github.com/damacus/robovac/issues/208)) ([67aaeb3](https://github.com/damacus/robovac/commit/67aaeb39068479bf32d0f3b2a3bece9ac1c8316a))
* **test:** add missing BATTERY feature to T2118 test expectations ([#220](https://github.com/damacus/robovac/issues/220)) ([f3fa3ff](https://github.com/damacus/robovac/commit/f3fa3ff4e6141839dd4be6e1f7ba94648ac70ba2))

## [1.3.2](https://github.com/damacus/robovac/compare/v1.3.1...v1.3.2) (2025-08-26)


### Bug Fixes

* correct autoReturn toggle logic and mode mappings ([#180](https://github.com/damacus/robovac/issues/180)) ([6dfd10d](https://github.com/damacus/robovac/commit/6dfd10d65951a3f4285d899718cbe667001c7f25))
* Update how codes are looked up ([#149](https://github.com/damacus/robovac/issues/149)) ([e06aed0](https://github.com/damacus/robovac/commit/e06aed02a02df3dd2075aaee393cf18593250d20))

## [1.3.1](https://github.com/damacus/robovac/compare/v1.3.0...v1.3.1) (2025-07-05)


### Bug Fixes

* (refactor) replace TUYA_CODES references with TuyaCodes class ([#141](https://github.com/damacus/robovac/issues/141)) ([5eabac6](https://github.com/damacus/robovac/commit/5eabac65ddf1a0d35ce5eb018c12e861e077b1b8))
* use model-specific code for start commands ([#139](https://github.com/damacus/robovac/issues/139)) ([f83f29e](https://github.com/damacus/robovac/commit/f83f29eb194158a478b421abbeb217420037c1cb))

## [1.3.0](https://github.com/damacus/robovac/compare/v1.2.5...v1.3.0) (2025-07-02)


### Features

* update node.js to v22.17.0 ([#132](https://github.com/damacus/robovac/issues/132)) ([e1b81fa](https://github.com/damacus/robovac/commit/e1b81fa84939310e693f5ea094b651330c8f51d9))

## [1.2.5](https://github.com/damacus/robovac/compare/v1.2.4...v1.2.5) (2025-06-24)


### Bug Fixes

* Refactor DPS codes ([#106](https://github.com/damacus/robovac/issues/106)) ([f96fef0](https://github.com/damacus/robovac/commit/f96fef0d09f78b41936c7581dce229182db6feb8))

## [1.2.4](https://github.com/damacus/robovac/compare/v1.2.3...v1.2.4) (2025-05-21)


### Bug Fixes

* fan speed list for T2181 ([#87](https://github.com/damacus/robovac/issues/87)) ([0f64f72](https://github.com/damacus/robovac/commit/0f64f7234f03a81593e928e55f15c49a56d7b206))

## [1.2.3](https://github.com/damacus/robovac/compare/v1.2.2...v1.2.3) (2025-05-13)


### Bug Fixes

* Add friendly heredocs to files so that we can all find models easier ([#86](https://github.com/damacus/robovac/issues/86)) ([604c403](https://github.com/damacus/robovac/commit/604c40394f2fab5920398ddca51caa61aa6c8537))
* Add T2267 and T2268 (L60 and L60 Hybrid) ([#81](https://github.com/damacus/robovac/issues/81)) ([aad9330](https://github.com/damacus/robovac/commit/aad93304934fba988117a8bab0f6d87b19aecc9d))

## [1.2.2](https://github.com/damacus/robovac/compare/v1.2.1...v1.2.2) (2025-05-07)


### Bug Fixes

* Fix init arguments in robovac ([#77](https://github.com/damacus/robovac/issues/77)) ([7d3c5df](https://github.com/damacus/robovac/commit/7d3c5df81cb543308483516c91cf0d1cb23ddc80))

## [1.2.1](https://github.com/damacus/robovac/compare/v1.2.0...v1.2.1) (2025-05-07)


### Bug Fixes

* Also bump the version in manifest.json ([#71](https://github.com/damacus/robovac/issues/71)) ([64b1f6b](https://github.com/damacus/robovac/commit/64b1f6ba8b0d6f1f31171d37eb9402fc2cd2b1d0))
* Fix return types from RoboVac ([#72](https://github.com/damacus/robovac/issues/72)) ([f9fb413](https://github.com/damacus/robovac/commit/f9fb413a474048ff4d1528c74586ab8e5ff65063))

## [1.2.0](https://github.com/damacus/robovac/compare/v1.1.0...v1.2.0) (2025-05-07)


### Features

* Migrate to v2 API ([#68](https://github.com/damacus/robovac/issues/68)) ([1b909cc](https://github.com/damacus/robovac/commit/1b909cc910a59290e1fba8814c194626c82cc377))

## [1.1.0](https://github.com/damacus/robovac/compare/v1.0.2...v1.1.0) (2025-05-07)


### Features

* Update workflows ([#56](https://github.com/damacus/robovac/issues/56)) ([04a855e](https://github.com/damacus/robovac/commit/04a855eb65c6858ec451e3e4e7c753f227c5adb0))


### Bug Fixes

* Add custom vaccums ([#53](https://github.com/damacus/robovac/issues/53)) ([4753e4d](https://github.com/damacus/robovac/commit/4753e4d6101bc67f9787afd285a0b14c3ab88ab4))
* Allow 2 blank lines in markdown ([#62](https://github.com/damacus/robovac/issues/62)) ([3ec9117](https://github.com/damacus/robovac/commit/3ec9117d2dcf155dcbd7dc0f20936b76bee1de0e))
* Codecov ([#65](https://github.com/damacus/robovac/issues/65)) ([10ccbda](https://github.com/damacus/robovac/commit/10ccbdaa85a7839edd21d00595c9bd249736aa35))

## [Unreleased]
