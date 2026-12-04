package writer;

import java.io.IOException;
import java.util.List;
import model.PersonName;

public interface NameWriter {

    void write(List<PersonName> names) throws IOException;
}
