from .parser import PrintNode, AssignNode

class Transpiler:
    def transpile(self, ast):
        code_lines = []
        for node in ast:
            if isinstance(node, PrintNode):
                code_lines.append(f"print({repr(node.value)})")
            elif isinstance(node, AssignNode):
                code_lines.append(f"{node.var_name} = {repr(node.value)}")
            else:
                raise TypeError(f"Неизвестный узел: {node}")
        return '\n'.join(code_lines)
