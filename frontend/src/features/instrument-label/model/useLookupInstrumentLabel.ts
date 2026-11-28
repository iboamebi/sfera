import { useMutation } from "@tanstack/react-query";

import { getInstrumentLabelByValue } from "../api/getInstrumentLabelByValue";

export function useLookupInstrumentLabel() {
  return useMutation({
    mutationFn: (value: string) => getInstrumentLabelByValue(value),
  });
}
