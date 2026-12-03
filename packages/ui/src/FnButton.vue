<script setup lang="ts">
import { Primitive, type PrimitiveProps } from "reka-ui";
import { tv, type VariantProps } from "tailwind-variants";

const button = tv({
  base:
    "inline-flex items-center justify-center gap-2.5 rounded-md font-sans font-bold whitespace-nowrap " +
    "transition-all duration-[var(--dur-steady)] ease-[var(--ease-steady)] " +
    "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-500 " +
    "disabled:opacity-50 disabled:pointer-events-none aria-disabled:opacity-50 aria-disabled:pointer-events-none",
  variants: {
    tone: {
      primary:
        "bg-primary-500 text-on-brand shadow-[var(--shadow-button)] hover:bg-primary-600 active:translate-y-px",
      secondary:
        "border border-primary-500 bg-transparent text-primary-500 hover:bg-primary-50 active:translate-y-px",
      soft: "bg-primary-50 text-primary-700 hover:bg-primary-100",
      quiet:
        "border border-border bg-surface text-text shadow-[var(--shadow-control)] hover:border-border-strong hover:bg-surface-muted",
      ghost:
        "border border-primary-500 bg-transparent text-primary-500 hover:bg-primary-50 active:translate-y-px",
      link: "text-primary-700 underline-offset-4 hover:underline px-0!",
      danger: "border border-danger-700 bg-surface text-danger-700 hover:bg-surface-muted",
    },
    size: {
      sm: "min-h-11 h-10 px-4 text-sm rounded-md",
      md: "min-h-11 h-11 px-5 text-sm rounded-md",
      lg: "min-h-[52px] h-[52px] px-7 text-base rounded-lg",
    },
    block: {
      true: "w-full",
      false: "",
    },
    iconOnly: {
      true: "aspect-square px-0",
      false: "",
    },
    shape: {
      default: "",
      pill: "rounded-full!",
    },
  },
  compoundVariants: [
    {
      tone: "ghost",
      iconOnly: true,
      class: "border-0 bg-transparent text-primary-700 hover:bg-primary-50",
    },
  ],
  defaultVariants: { tone: "quiet", size: "md", block: false, iconOnly: false },
});

type Props = PrimitiveProps & {
  tone?: VariantProps<typeof button>["tone"];
  size?: VariantProps<typeof button>["size"];
  block?: boolean;
  iconOnly?: boolean;
  shape?: "default" | "pill";
  loading?: boolean;
  type?: "button" | "submit" | "reset";
};
const props = withDefaults(defineProps<Props>(), {
  as: "button",
  type: "button",
  block: false,
  iconOnly: false,
  shape: "default",
});
</script>

<template>
  <Primitive
    :as="props.as"
    :as-child="props.asChild"
    :type="props.as === 'button' ? props.type : undefined"
    :aria-busy="props.loading || undefined"
    :disabled="props.as === 'button' && props.loading ? true : undefined"
    :class="
      button({
        tone: props.tone,
        size: props.size,
        block: props.block,
        iconOnly: props.iconOnly,
        shape: props.shape,
      })
    "
  >
    <span
      v-if="props.loading"
      class="size-4 animate-spin rounded-full border-2 border-current border-t-transparent motion-reduce:animate-none"
      aria-hidden="true"
    />
    <slot />
  </Primitive>
</template>
