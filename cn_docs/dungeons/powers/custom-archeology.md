# 🏺CustomArcheology 考古发掘（`room_archeology`）

`room_archeology` 允许在禁建地牢房间中放置 **CustomArcheology** 考古方块，让玩家使用配套刷子发掘并把战利品带出副本，而无需开放全房破坏权限。

---

## 前置要求

1. 在运行副本的服务器上安装配套的 **CustomArcheology 2.3.1** 构建（提供 `ArcheologyExcavateEvent` 与考古方块实例 ID）及其前置 **PacketEvents**。
2. 在 Velocity 跨服模式下，CustomArcheology 与 PacketEvents 安装在 **Worker 副本服**上即可。
3. 引用的 CustomArcheology 方块 ID 必须**禁用重生（non-respawning）**；启用重生的方块会在 `/dungeon reload` 校验阶段被拒绝。

---

## 配置步骤

### 1. 在房间模板中放置非实体 `anchor` POI

在 `.droom.json` 的 `pois` 中添加一个位于空格且不带方块的 `anchor` POI：

```json
{
  "id": "excavation",
  "type": "anchor",
  "position": [6, 1, 6]
}
```

### 2. 在房间 Power 的 `on-flow-ready` 中配置 `room_archeology`

```yaml
powers:
  on-flow-ready:
    abilities:
      ruin_dig:
        type: room_archeology
        anchor: excavation
        block: suspicious_stone
```

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `anchor` | 字符串 | 是 | 房间模板中位于空格的非实体 `anchor` POI ID |
| `block` | 字符串 | 是 | CustomArcheology 中已禁用重生的考古方块 ID |

### 3. 为玩家提供配套刷子

通过地牢档案的 `starter-kit`、宝箱战利品表或 `room_trade` 商店向玩家提供对应的 CustomArcheology 刷子。

---

## 运行时保护与战利品规则

* **游戏模式自动切换**：若副本默认为 `ADVENTURE`（冒险模式）且本局包含有效的 `room_archeology` 方块，UltimateDungeon 会自动将玩家切换为 `SURVIVAL` 模式以允许刷子交互，离场后恢复原模式。
* **方块保护**：已放置的考古方块受破坏与爆炸保护，仅允许本局活跃队员在副本运行期间进行正常刷掘。
* **单次发掘与带出**：每个发掘点每局只能被发掘一次。刷出的物品会自动打上本局战利品标签，拾取后可随成功撤离带出副本。
* **自动清理**：房间重置（`room_reset`）或副本卸载时，插件只清理本局放置的考古方块登记并还原原方块状态，不会误清同坐标的替换方块。
