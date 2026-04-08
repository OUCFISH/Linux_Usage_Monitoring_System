import { Card, Table, Tag } from "antd";

import { PageHeader } from "../components/PageHeader";

export function AlertsPage() {
  return (
    <div className="page-section">
      <PageHeader title="告警中心" description="查看当前告警、恢复记录和规则命中情况。" />
      <Card bordered={false} style={{ borderRadius: 16 }}>
        <Table
          dataSource={[
            {
              key: "1",
              rule: "placeholder_alert",
              target: "local",
              severity: "warning",
              status: "recovered"
            }
          ]}
          columns={[
            { title: "规则", dataIndex: "rule" },
            { title: "对象", dataIndex: "target" },
            {
              title: "级别",
              dataIndex: "severity",
              render: (value: string) => <Tag color={value === "critical" ? "red" : "orange"}>{value}</Tag>
            },
            {
              title: "状态",
              dataIndex: "status",
              render: (value: string) => <Tag color={value === "recovered" ? "green" : "red"}>{value}</Tag>
            }
          ]}
        />
      </Card>
    </div>
  );
}

