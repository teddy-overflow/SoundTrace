class FingerprintMatcher:
    """Сравнивает акустические отпечатки музыкальных произведений."""

    # Максимальное количество различающихся битов.
    MAX_BIT_ERROR = 2

    # Максимальное смещение при сравнении отпечатков.
    MAX_ALIGN_OFFSET = 120

    def compare(
        self,
        query_fingerprint: list[int],
        reference_fingerprint: list[int],
    ) -> float:
        """Сравнивает два отпечатка с учётом возможного смещения."""

        # Получаем длину обоих отпечатков.
        query_size = len(query_fingerprint)
        reference_size = len(reference_fingerprint)

        # Если один из отпечатков пустой, сходство равно нулю.
        if query_size == 0 or reference_size == 0:
            return 0.0

        # Создаём словарь для подсчёта совпадений при разных смещениях.
        offset_counts = {}

        # Перебираем элементы короткого отпечатка.
        for i in range(query_size):

            # Проверяем все позиции полного отпечатка,
            # чтобы находить фрагменты с произвольным смещением.
            j_begin = 0
            j_end = reference_size

            for j in range(j_begin, j_end):

                # Считаем количество различающихся битов.
                bit_error = (
                    query_fingerprint[i] ^ reference_fingerprint[j]
                ).bit_count()

                # Засчитываем достаточно похожие элементы.
                if bit_error <= self.MAX_BIT_ERROR:

                    # Группируем совпадения по смещению.
                    offset = i - j

                    offset_counts[offset] = (
                        offset_counts.get(offset, 0) + 1
                    )

        # Если совпадений нет, возвращаем нулевое сходство.
        if not offset_counts:
            return 0.0

        # Находим максимальное количество совпадений при одном смещении.
        top_count = max(offset_counts.values())

        # Рассчитываем итоговое сходство.
        return top_count / min(query_size, reference_size)  