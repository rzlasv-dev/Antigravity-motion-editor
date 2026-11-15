import rawTokens from "../../design-system/tokens.json" with { type: "json" };

export type DesignTokens = typeof rawTokens;

export const tokens: DesignTokens = rawTokens;
