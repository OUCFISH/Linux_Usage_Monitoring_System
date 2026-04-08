import { Card, Statistic } from "antd";

export function StatCard(props: { title: string; value: string | number; suffix?: string }) {
  return (
    <Card bordered={false} style={{ borderRadius: 16 }}>
      <Statistic title={props.title} value={props.value} suffix={props.suffix} />
    </Card>
  );
}

