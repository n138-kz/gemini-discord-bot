# gemini-discord-bot docs

## Base flow

```mermaid

flowchart TB
  node_11["起動\ninit\ndocker compose up"]
  node_12["設定読込み"]
  node_13["Discord認証\nclient.run()"]
  node_19["起動完了\non_ready()"]

  node_21["生成リクエスト\non_message()"]
  node_22["設定読込み"]

  node_101@{shape: doc, label: ".env"}
  node_102@{shape: doc, label: "/etc/custom/user.json"}

  node_201[/"TOKEN_DISCORD"/]
  node_202[/"ユーザごとの設定"/]

  node_11 --> node_12
  node_12 --> node_13
  node_13 --> node_19

  node_21 --> node_22
  node_101 --> node_201
  node_201 --> node_12
  node_102 --> node_202
  node_202 --> node_22


```

###