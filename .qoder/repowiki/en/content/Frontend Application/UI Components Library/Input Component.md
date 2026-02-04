# Input Component

<cite>
**Referenced Files in This Document**
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [label.tsx](file://frontend/src/components/ui/label.tsx)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [package.json](file://frontend/package.json)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [utils.ts](file://frontend/src/lib/utils.ts)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive documentation for the Input component used across the frontend. It covers form field integration, validation states, styling approaches, variants, disabled states, error handling patterns, and accessibility features. It also explains integration with form libraries such as React Hook Form and Zod validation schemas, demonstrates different input types (text, email, password, number), and outlines guidelines for input formatting, masking, real-time validation feedback, responsive design, and mobile touch optimization.

## Project Structure
The Input component is part of the shared UI library and integrates with form components and validation utilities. The relevant files include the Input component itself, associated Label component, form examples using React Hook Form and Zod, and Tailwind configuration for styling.

```mermaid
graph TB
subgraph "UI Components"
Input["Input<br/>(frontend/src/components/ui/input.tsx)"]
Label["Label<br/>(frontend/src/components/ui/label.tsx)"]
end
subgraph "Form Examples"
LoginForm["LoginForm<br/>(frontend/src/components/auth/login-form.tsx)"]
CreatePage["Create Delivery Page<br/>(frontend/src/app/deliveries/create/page.tsx)"]
end
subgraph "Styling & Utils"
Tailwind["Tailwind Config<br/>(frontend/tailwind.config.js)"]
Utils["Utilities<br/>(frontend/src/lib/utils.ts)"]
end
subgraph "Dependencies"
RHF["React Hook Form<br/>(frontend/package.json)"]
Zod["Zod<br/>(frontend/package.json)"]
end
LoginForm --> Input
LoginForm --> Label
CreatePage --> Input
CreatePage --> Label
Input --> Tailwind
Input --> Utils
LoginForm --> RHF
LoginForm --> Zod
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L174-L303)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [package.json](file://frontend/package.json#L1-L50)

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L174-L303)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [package.json](file://frontend/package.json#L1-L50)

## Core Components
- Input component: A thin wrapper around the native HTML input element with consistent styling and disabled state handling.
- Label component: Provides accessible labeling for form controls with disabled state styling.
- Form integration: Demonstrated via React Hook Form and Zod for validation and controlled inputs.
- Styling foundation: Tailwind CSS with theme tokens for borders, backgrounds, and focus states.

Key capabilities:
- Controlled integration with React Hook Form using the register function.
- Zod-based validation schemas for runtime type checking.
- Accessible labeling with htmlFor and proper semantic association.
- Disabled state propagation to prevent interaction and reflect reduced opacity.
- Focus-visible ring for keyboard navigation accessibility.
- Placeholder text styling aligned with theme tokens.

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L13-L31)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L186-L207)

## Architecture Overview
The Input component participates in a broader form architecture that includes:
- Form state management via React Hook Form.
- Validation resolution via Zod resolvers.
- UI feedback through error messages and disabled states.
- Accessibility through labels and focus management.

```mermaid
sequenceDiagram
participant User as "User"
participant Form as "React Hook Form"
participant Input as "Input Component"
participant Label as "Label Component"
participant Schema as "Zod Schema"
User->>Label : Click label or focus input
Label-->>Input : htmlFor association
User->>Input : Type value
Input-->>Form : register(name) callback
Form->>Schema : validate(value)
Schema-->>Form : validation result
Form-->>Input : show/hide error message
Input-->>User : disabled state during submission
```

**Diagram sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L25-L31)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L55-L80)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L20)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L7-L21)

## Detailed Component Analysis

### Input Component Implementation
The Input component:
- Accepts all native input attributes via HTMLInputTypeAttributes.
- Applies a consistent base class string for sizing, borders, background, padding, and focus-visible ring.
- Merges additional className via a utility that combines and merges Tailwind classes.
- Inherits disabled behavior from the underlying input element.

```mermaid
classDiagram
class Input {
+InputProps props
+forwardRef<HTMLInputElement, InputProps>()
+className : string
+type : string
+disabled : boolean
+placeholder : string
}
class InputProps {
+string className
+string type
+HTMLInputAttributes
}
Input --> InputProps : "extends"
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L21)

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)

### Label Component Integration
The Label component:
- Wraps Radix UI Label primitive for enhanced accessibility.
- Uses variant classes to reflect disabled state styling.
- Supports forwardRef for DOM access and merging of custom classes.

```mermaid
classDiagram
class Label {
+LabelPrimitive.Root
+variant classes
+disabled state styling
+forwardRef
}
```

**Diagram sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L20)

**Section sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)

### Form Integration with React Hook Form and Zod
The LoginForm demonstrates:
- Zod schema definition with required fields and error messages.
- React Hook Form resolver integration for validation.
- Controlled input registration via register.
- Conditional rendering of error messages.
- Disabled state during submission to prevent duplicate submissions.

```mermaid
sequenceDiagram
participant Form as "LoginForm"
participant RHF as "React Hook Form"
participant Zod as "Zod Resolver"
participant Input as "Input"
Form->>RHF : useForm({ resolver : zodResolver(schema) })
RHF->>Zod : validate(formData)
Zod-->>RHF : { errors, values }
RHF-->>Form : formState.errors
Form->>Input : {...register(field)}
Form-->>Input : disabled during submit
```

**Diagram sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L13-L31)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L25-L31)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L55-L80)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)

### Number Input Example in Delivery Creation
The Create Delivery page showcases numeric inputs:
- Latitude and longitude inputs configured as numbers with decimal steps.
- Package weight and value inputs with numeric constraints and step values.
- Controlled registration with valueAsNumber for accurate parsing.

```mermaid
flowchart TD
Start(["Render Numeric Inputs"]) --> Register["Register with React Hook Form"]
Register --> Validate["Validate with Zod Schema"]
Validate --> Valid{"Valid?"}
Valid --> |Yes| Submit["Enable Submit"]
Valid --> |No| ShowError["Display Error Message"]
Submit --> End(["Form Ready"])
ShowError --> End
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L186-L207)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L207-L274)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L274-L287)

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L186-L303)

### Input Variants and Styling Approaches
- Base styling: Consistent height, rounded corners, border tokens, background tokens, padding, placeholder tokens, and focus-visible ring.
- Disabled state: Cursor and opacity adjustments to indicate non-interactive state.
- Extensibility: Additional className prop allows stacking custom styles with the base class string.

```mermaid
graph LR
Base["Base Classes"] --> Size["Size Tokens"]
Base --> Border["Border Tokens"]
Base --> Background["Background Tokens"]
Base --> Focus["Focus Ring"]
Base --> Disabled["Disabled State"]
Custom["Custom className"] --> Merge["Merged via cn()"]
Merge --> Render["Applied to input element"]
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L12-L15)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Accessibility Features
- Proper labeling: Labels use htmlFor to associate with input ids, enabling click-to-focus and screen reader association.
- Focus management: Focus-visible ring ensures keyboard navigation visibility.
- Disabled state: Disabled inputs receive appropriate cursor and opacity styling for assistive technologies.
- Semantic primitives: Label uses Radix UI primitives for improved accessibility.

```mermaid
flowchart TD
Label["Label with htmlFor"] --> Input["Input with matching id"]
Input --> FocusRing["Focus-visible ring"]
Input --> DisabledState["Disabled styling"]
ScreenReader["Screen Reader"] --> Label
ScreenReader --> Input
```

**Diagram sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L15-L19)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L55-L80)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L13)

**Section sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L55-L80)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L13)

### Error Handling Patterns
- Real-time validation: Errors are conditionally rendered below inputs when validation fails.
- Controlled disabling: Inputs and buttons are disabled during asynchronous submission to prevent invalid states.
- Toast notifications: Non-field errors surface via toast components with appropriate severity.

```mermaid
flowchart TD
Submit["User submits form"] --> Async["Async operation"]
Async --> Success{"Success?"}
Success --> |Yes| ToastSuccess["Show success toast"]
Success --> |No| ToastError["Show error toast"]
ToastSuccess --> Enable["Enable inputs/buttons"]
ToastError --> Enable
```

**Diagram sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L76-L80)

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L76-L80)

### Responsive Design and Mobile Touch Optimization
- Fluid width: Inputs use width utilities to adapt to container layouts.
- Touch-friendly sizing: Standard height tokens ensure comfortable touch targets.
- Adaptive containers: Grid layouts in forms adjust column counts for smaller screens.

Practical considerations:
- Prefer full-width inputs on mobile forms for easier tapping.
- Use appropriate spacing and padding to avoid accidental taps.
- Combine with labels positioned above inputs on small screens for better readability.

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L186-L303)
- [tailwind.config.js](file://frontend/tailwind.config.js#L14-L16)

## Dependency Analysis
External dependencies supporting the Input component ecosystem:
- React Hook Form: Form state management and controlled inputs.
- Zod: Validation schemas and resolver integration.
- Radix UI: Accessible primitives for labels.
- Tailwind CSS: Utility-first styling and theme tokens.
- class-variance-authority and clsx/tailwind-merge: Class composition utilities.

```mermaid
graph TB
Input["Input Component"] --> RHF["React Hook Form"]
Input --> Tailwind["Tailwind CSS"]
Input --> Utils["Utility Functions"]
LoginForm["LoginForm"] --> RHF
LoginForm --> Zod["Zod"]
LoginForm --> Input
LoginForm --> Label
CreatePage["Create Delivery Page"] --> Input
CreatePage --> Label
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L2)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L4-L11)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L5)
- [package.json](file://frontend/package.json#L36-L38)

**Section sources**
- [package.json](file://frontend/package.json#L12-L44)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L2)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L4-L11)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L1-L5)

## Performance Considerations
- Keep validation lightweight: Prefer server-side validation for complex checks; use client-side Zod for basic constraints.
- Debounce heavy validations: For real-time suggestions, debounce input handlers to reduce re-renders.
- Minimize class merging overhead: Use minimal additional className values; rely on Tailwind utilities for styling.
- Disable interactive states during async operations: Prevent redundant submissions and improve perceived performance.

## Troubleshooting Guide
Common issues and resolutions:
- Input not updating: Ensure register is applied to the input and the field name matches the schema.
- Validation not triggering: Confirm the resolver is provided to useForm and the schema is correctly defined.
- Disabled state not applying: Verify the disabled prop is passed and not overridden by custom styles.
- Focus ring not visible: Check focus-visible ring classes and ensure keyboard navigation is tested.
- Label not associated: Confirm htmlFor matches the input id and the Label component is used.

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L25-L31)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L55-L80)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L13)

## Conclusion
The Input component provides a consistent, accessible, and extensible foundation for form inputs across the application. Combined with Label, React Hook Form, and Zod, it enables robust form experiences with clear validation feedback, proper accessibility, and responsive design. By following the guidelines outlined here, teams can maintain a cohesive input UX while leveraging powerful validation and styling systems.

## Appendices

### Input Types and Behaviors
- Text: General-purpose input with placeholder guidance.
- Password: Masks input characters for privacy.
- Number: Restricts input to numeric values with optional min/max and step attributes.
- Email: Leverages browser validation for email format (when supported).

Integration examples:
- Text and password inputs in LoginForm.
- Numeric inputs for coordinates and measurements in the Create Delivery page.

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L56-L76)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L201-L207)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L263-L270)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L277-L283)

### Formatting and Masking Guidelines
- Use controlled inputs with register to manage values.
- For currency or numeric formatting, apply formatting in handlers or effects; avoid masking libraries that break accessibility.
- For phone numbers or other structured inputs, prefer pattern attributes and input modes where appropriate.

[No sources needed since this section provides general guidance]