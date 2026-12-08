import wattanAssistantIcon from '../../assets/wattan-assistant.webp';

export default function AssistantIcon({ size = 24 }: { size?: number }) {
  return (
    <img className="assistant-brand-icon" src={wattanAssistantIcon} width={size} height={size} alt="" />
  );
}
