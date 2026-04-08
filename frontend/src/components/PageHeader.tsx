import { Typography } from "antd";

export function PageHeader(props: { title: string; description: string }) {
  return (
    <div style={{ marginBottom: 20 }}>
      <Typography.Title level={2} style={{ marginBottom: 4 }}>
        {props.title}
      </Typography.Title>
      <Typography.Paragraph type="secondary" style={{ marginBottom: 0 }}>
        {props.description}
      </Typography.Paragraph>
    </div>
  );
}

