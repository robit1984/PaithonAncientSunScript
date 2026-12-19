# Грамматика PaithonAncientSunScript (v3.0)

## Лексика
- Кодировка: UTF-8 (BOM в начале файла автоматически снимается).
- Комментарии: от `#` до конца строки.
- Разделитель операторов: перевод строки или `;`.
- Блоки кода: фигурные скобки `{ ... }`.
- Строки: `"..."` или `'...'` с поддержкой `\n`, `\t`, `\"`, `\\`.
- Числа: целые (`42`) и с плавающей точкой (`3.14`).

## Упрощённая EBNF

```ebnf
program        = { statement } ;
statement      = print_stmt
               | assign_stmt
               | if_stmt
               | while_stmt
               | for_range_stmt
               | foreach_stmt
               | func_def_stmt
               | return_stmt
               | import_stmt
               | from_import_stmt
               | "विरामः"
               | "अनुवर्तय"
               | expr_stmt ;

print_stmt     = "अस्ति" expr [ "इति उद्घोषय" ] ;
assign_stmt    = ( "भवतु" | "अस्मि" ) ( STRING expr | target "=" expr ) ;
if_stmt        = "यदि" cond block { "अन्यथायदि" cond block } [ "अन्यथा" block ] ;
while_stmt     = "पुनः" cond block ;
for_range_stmt = "पुनःपर्यन्तम्" [ "(" ] IDENT "=" expr "," expr [ "," expr ] [ ")" ] block ;
foreach_stmt   = "प्रत्येकम्" [ "(" ] IDENT "अन्तः" expr [ ")" ] block ;
func_def_stmt  = "कार्यम्" IDENT "(" [ IDENT { "," IDENT } ] ")" block ;
return_stmt    = "प्रत्यावर्तय" [ expr ] ;
import_stmt    = "आनय" dotted_name [ "यथा" IDENT ] ;
from_import    = "ततः" dotted_name "आनय" IDENT [ "यथा" IDENT ] { "," IDENT [ "यथा" IDENT ] } ;
block          = "{" { statement } "}" ;
```

## История совместимости
- **v1:** `अस्मि "x" 5` и `अस्ति "текст"` — полностью поддерживаются.
- **v2:** добавлены арифметика, сравнения, `यदि`/`अन्यथा`, `पुनः`, `पुनःपर्यन्तम्`, опциональный хвост `इति उद्घोषय`; исправлены 3 ошибки черновика (порядок `PRINT_END`, порядок `FOR`/`WHILE`, скобки в `for`).
- **v3:** добавлены `भवतु`, функции (`कार्यम्`/`प्रत्यावर्तय`), импорты (`आनय`, `ततः`), списки/словари/методы, цикл `प्रत्येकम्`, логика (`च`/`वा`/`न`), песочница и Telegram-бот.
